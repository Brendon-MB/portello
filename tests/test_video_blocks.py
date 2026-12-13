import pytest
from app import portal
from app.video_blocks import source
from test_portal import setup
from test_application_behavior import state, write


@pytest.mark.parametrize('url', ['https://youtu.be/dQw4w9WgXcQ','https://www.youtube.com/watch?v=dQw4w9WgXcQ&feature=share','https://youtube.com/shorts/dQw4w9WgXcQ','https://www.youtube-nocookie.com/embed/dQw4w9WgXcQ'])
def test_youtube_links_use_fixed_embed_origin(url):
    assert source(url)==dict(kind='youtube',url='https://www.youtube-nocookie.com/embed/dQw4w9WgXcQ')


@pytest.mark.parametrize('url', ['javascript:alert(1)','file:///video.mp4','https://user:pass@host/video.mp4','https://youtube.com/watch?v=bad','https://youtube.com/playlist?list=test','https://host:bad/video.mp4'])
def test_invalid_video_sources_are_rejected(url):
    with pytest.raises(ValueError):source(url)


@pytest.mark.parametrize('url,marker', [('http://192.168.50.100:8080/tutorial.mp4','<video class="portal-video-file"'),('https://youtu.be/dQw4w9WgXcQ','<iframe src="https://www.youtube-nocookie.com/embed/dQw4w9WgXcQ"')])
def test_video_block_publish_render_and_policy(client,url,marker):
    setup(client)
    layout, revision=state()
    layout['blocks']=[dict(id='tutorial-video',kind='video',region='main',span=12,order=10,title='Getting started',body='Follow this guide.',url=url)]
    assert write(client,layout,revision).status_code==200
    response=client.get('/home')
    assert marker in response.text
    assert 'Getting started' in response.text and 'Follow this guide.' in response.text
    policy=response.headers['content-security-policy']
    assert 'https://www.youtube-nocookie.com' in policy
    assert "media-src 'self' https: http:" in policy
    assert 'autoplay' not in response.text
