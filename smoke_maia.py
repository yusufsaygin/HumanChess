"""Run against local HTTP server with Playwright and network access."""
import os, time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    args=['--no-sandbox']
    if os.getenv('HTTPS_PROXY'):
        args.append('--proxy-server='+os.environ['HTTPS_PROXY'])
    browser=p.chromium.launch(executable_path=os.getenv('CHROME'),args=args)
    page=browser.new_page(viewport={'width':390,'height':844},is_mobile=True,
                          ignore_https_errors=os.getenv('TEST_PROXY_TLS')=='1')
    requests=[]
    def track(r):
        if r.url.endswith('.onnx'):
            requests.append(time.monotonic())
    def finish(r):
        if r.url.endswith('.onnx'):
            print('download seconds',time.monotonic()-requests[-1])
    page.on('request',track)
    page.on('requestfinished',finish)
    def ready():
        page.wait_for_function("['Kolay','Orta','Zor'].includes(document.querySelector('#difficulty').innerText)",timeout=90000)
        assert page.inner_text('#estimate').startswith('%')
    for i in range(2):
        t=time.monotonic()
        page.goto(os.getenv('TEST_URL','http://127.0.0.1:8766/'))
        ready()
        print('first result',i,time.monotonic()-t)
        assert page.evaluate('document.body.scrollWidth<=innerWidth')
        assert len(requests)==1
    page.wait_for_selector('#depth:text("14")',state='attached')
    before=page.inner_text('#estimate')
    page.select_option('#pace','blitz')
    assert before==page.inner_text('#estimate')
    page.select_option('#network','Chess.com')
    assert 'yaklaşık' in page.inner_text('#estimateTitle')
    for game in ['1. f3 e5 2. g4 Qh4# 0-1','8/p3r1kp/5p2/1B3qp1/1pP5/6K1/P5P1/3R4 b - - 8 35','8/p3r1kp/5p2/1Bq3p1/1pP5/5K2/P5P1/3R4 b - - 6 34']:
        page.click('#open')
        page.fill('#entry',game)
        page.click('#load')
        ready()
        page.wait_for_selector('#depth:text("14")',state='attached')
        assert 'Kazancı koruyan' in page.inner_text('#maiaStatus')
        assert 'En kısa mat' in page.inner_text('#fastMate')
        print(page.inner_text('#estimate'),page.inner_text('#difficulty'),page.inner_text('#playedPolicy'))
        if game.startswith('1.'):
            assert 'Qh4#' in page.inner_text('#playedPolicy')
    assert len(requests)==1
    page.click('#open')
    page.fill('#entry','7k/8/5KQ1/8/8/8/8/8 w - - 0 1')
    page.click('#load')
    ready()
    page.wait_for_selector('#depth:text("14")',state='attached')
    assert 'M1' in page.inner_text('#fastMate')
    def percent(id):
        return float(page.inner_text(id).split('%')[-1].replace(',','.'))
    assert percent('#estimate')>percent('#fastMate')
    page.click('#lang')
    assert page.locator('html').get_attribute('lang')=='en'
    assert page.inner_text('#profile')=='Accuracy'
    assert 'Fastest mate' in page.inner_text('#fastMate')
    page.wait_for_selector('#arrows path')
    page.click('#toggleArrows')
    assert not page.locator('#arrows path').count()
    page.click('#toggleArrows')
    before=page.locator('#arrows path').first.get_attribute('transform')
    page.click('#flip')
    assert before!=page.locator('#arrows path').first.get_attribute('transform')
    page.click('#open')
    page.fill('#entry','''[Event "New"]
[White "Test"]
[Black "Opponent"]
[Date "2025.10.02"]

1. e4 e5 2. Nf3 *

[Event "Old"]
[White "Test"]
[Black "Other"]
[Date "2025.10.01"]

1. e4 e5 2. Bc4 *''')
    page.click('#load')
    page.wait_for_selector('#personal:not(:empty)')
    assert 'Personal' in page.inner_text('#personal')
    page.wait_for_selector('#grade:not(:empty)')
    page.wait_for_function("document.getElementById('curve').getAttribute('d').includes('100 ')")
    page.click('#graph',position={'x':2,'y':15})
    assert page.is_disabled('#prev')
    page.click('#lang')
    assert page.inner_text('#profile')=='Doğruluk'
    browser.close()
