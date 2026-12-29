"""Run with playwright and Chromium while serving on port 8766."""
from playwright.sync_api import sync_playwright
import os

with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.getenv("CHROME"),args=["--no-sandbox","--no-proxy-server"])
    page=browser.new_page(viewport={"width":390,"height":844})
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.set_default_timeout(8000)
    page.goto('http://127.0.0.1:8766/')
    page.select_option('#pace','blitz')
    page.fill('#elo','2100')
    page.press('#elo','Tab')
    page.wait_for_selector('#rateTitle:text("En sık")')
    print(page.inner_text('#observed'))
    page.click('#open')
    page.fill('#entry','1. f3 e5 2. g4 Qh4# 0-1')
    page.click('#load')
    page.wait_for_selector('#origin:text("5824/7958")')
    print(page.inner_text('#origin'),page.inner_text('#rate'))
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.fill('#elo','500')
    page.press('#elo','Tab')
    page.wait_for_selector('#origin:text("178/539")')
    assert page.inner_text('#equivalent').startswith('%')
    print(page.inner_text('#observed'),page.inner_text('#equivalent'))
    page.select_option('#clock',':low')
    assert '178/539' not in page.inner_text('#origin')
    page.fill('#elo','4000')
    page.press('#elo','Tab')
    assert page.input_value('#elo')=='2500'
    assert page.input_value('#scale')=='2500'
    page.select_option('#clock','')
    for mode in ('bullet','rapid','blitz','classical'):
        page.select_option('#pace',mode)
        assert page.input_value('#elo')=='2500'
        assert page.inner_text('#equivalent').startswith('%')
        assert 'Tüm tempolar' not in page.inner_text('body')
        assert page.inner_text('#eqTitle')=='Bu konum · model tahmini'
        if mode=='bullet':
            page.click('#gm summary')
            assert '%' in page.inner_text('#gmResult')
            old=page.inner_text('#gmResult')
            page.select_option('#clock',':low')
            assert old!=page.inner_text('#gmResult')
            page.select_option('#clock','')
        if mode=='classical':
            assert 'Yetersiz veri' in page.inner_text('#gmResult')
            assert 'classical' not in page.inner_text('#equivalentCount')
    page.select_option('#network','Chess.com')
    assert page.input_value('#pace')=='rapid'
    assert page.is_disabled('#pace option[value=classical]')
    assert page.inner_text('#rate')=='—'
    assert page.is_hidden('#gm')
    page.select_option('#pace','blitz')
    page.fill('#elo','1200')
    page.press('#elo','Tab')
    page.wait_for_selector('#origin:text("1694/2521")')
    assert page.inner_text('#equivalent').startswith('%')
    page.select_option('#clock',':low')
    assert '1694/2521' not in page.inner_text('#origin')
    page.select_option('#clock','')
    page.click('#start')
    page.wait_for_selector('#origin:text("3889/5513")')
    page.click('#end')
    page.click('#prev')
    page.wait_for_selector('#origin:text("1694/2521")')
    page.select_option('#network','Lichess')
    page.select_option('#pace','classical')
    page.click('#prev')
    page.wait_for_selector('#depth:text("14")')
    page.select_option('#pace','blitz')
    page.fill('#elo','500')
    page.press('#elo','Tab')
    for distance,fen in [(2,'8/p3r1kp/5p2/1B3qp1/1pP5/6K1/P5P1/3R4 b - - 8 35'),
                         (3,'8/p3r1kp/5p2/1Bq3p1/1pP5/5K2/P5P1/3R4 b - - 6 34')]:
        page.click('#open')
        page.fill('#entry',fen)
        page.click('#load')
        page.wait_for_selector('#depth:text("14")')
        page.select_option('#clock','')
        assert page.inner_text('#difficulty')==f'M{distance}'
        print(distance,page.inner_text('#observed'),page.inner_text('#equivalent'))
        assert page.inner_text('#equivalent').startswith('%')
        page.select_option('#network','Chess.com')
        page.fill('#elo','1200')
        page.press('#elo','Tab')
        assert ('769/1349' if distance==2 else '365/652') in page.inner_text('#origin')
        assert page.inner_text('#equivalent').startswith('%')
        page.select_option('#network','Lichess')
        page.fill('#elo','500')
        page.press('#elo','Tab')
    assert not errors,errors
    browser.close()
