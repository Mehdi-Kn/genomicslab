"""Optional browser acceptance tests and combined reader. Requires Playwright and Chrome."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import json

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "_site"


class ReaderServer(ThreadingHTTPServer):
    # Chrome opens parallel connections for Quarto's local scripts and styles.
    request_queue_size = 128


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def print_reader(page, origin):
    names = ['modules/04-statistics','stats-design','stats-uncertainty','stats-randomization',
             'stats-decisions','stats-plants','stats-review']
    chapters = []
    for name in names:
        page.goto(origin + '/website/' + name + '.html')
        chapters.append(page.locator('main').evaluate("""main=>{
            const copy=main.cloneNode(true);
            copy.querySelectorAll('p').forEach(p=>{
              if (/^(Practice index ·|Statistics guide ·|Allow about |Chapter guide ·|Back to |Download all 15 diagrams|Explore NGS fundamentals)/.test(p.textContent.trim())) p.remove();
            });
            copy.querySelector('#quick-check')?.remove();
            copy.querySelectorAll('.gl-tools,.gl-track,.gl-quiz,.gl-number,.gl-download,.gl-btn,.anchorjs-link,.code-copy-button,.callout-toggle').forEach(e=>e.remove());
            copy.querySelectorAll('img').forEach(img=>{img.src=img.src;img.loading='eager'});
            copy.querySelectorAll('a').forEach(a=>{
              if(a.href.startsWith(location.origin)) a.removeAttribute('href');
            });
            copy.querySelectorAll('.collapse').forEach(e=>e.classList.add('show'));
            return copy.innerHTML;
        }"""))
    for i,questions in [
        (1, ["What is the outcome and its measurement unit?", "What was sampled or assigned independently?",
             "What other process could produce the observed pattern?", "Which records would clarify the design?"]),
        (4, ["Which comparison was chosen before inspecting the results?",
             "Which libraries were removed and why?", "Which conclusions changed after filtering?",
             "Which comparisons belong in the same family?"])]:
        chapters[i] += '<h2>Worksheet · ' + ('Study design' if i==1 else 'Analysis decisions') + '</h2>'
        for j,question in enumerate(questions,1):
            chapters[i]+=f'<p><b>{j}. {question}</b></p><div class="ruled"></div>'
    page.evaluate("""parts=>{
        document.body.className='';
        document.body.innerHTML=parts.map(p=>'<article>'+p+'</article>').join('');
        document.title='GenomicsLab | Biological statistics';
    }""", chapters)
    page.add_style_tag(content="""
      @page {size:A4; margin:19mm 18mm 18mm}
      html,body {display:block!important;margin:0!important;padding:0!important;font:10.5pt/1.37 Arial,sans-serif!important;color:#152f41!important}
      .ruled {height:27mm;background:repeating-linear-gradient(white 0,white 7.6mm,#bacfce 7.7mm,#bacfce 7.85mm)}
      article+article {break-before:page}
      article,section,header {display:block!important;max-width:100%!important}
      h1 {font-size:23pt!important;color:#164458!important;font-weight:700!important}
      h2 {font-size:15pt!important; margin:14pt 0 6pt!important;color:#00675e!important}
      .callout-body-container {break-inside:avoid}
      h3 {font-size:12pt!important}
      h1,h2,h3,header {break-after:avoid!important}
      p,li {orphans:3;widows:3}
      p {margin:0 0 6pt}
      table,figure,.gl-lab,.callout,pre,blockquote {break-inside:avoid!important}
      table {font-size:9.2pt!important;width:100%!important}
      img {max-width:100%!important;max-height:67mm;object-fit:contain}
      figure {margin:8pt 0!important;text-align:center}
      figcaption {font-size:9pt!important;text-align:left}
      pre,pre code,pre code span {white-space:pre-wrap!important;overflow-wrap:anywhere!important;font-size:8.5pt!important}
      a:not([href]) {color:inherit;text-decoration:none}
      .gl-lab {padding:8pt;margin:7pt 0}
      .gl-lab label {display:block;margin:0}
      .gl-lab b {float:none;margin-left:1em}
      .gl-result {margin:0;padding:4pt}
      .callout-body {display:block!important}
    """)
    page.evaluate("async ()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode()))}")
    output=ROOT/'output/pdf/statistics.pdf'
    output.parent.mkdir(parents=True,exist_ok=True)
    page.pdf(path=str(output),print_background=True,prefer_css_page_size=True,display_header_footer=True,
             header_template='<div style="font:9px Arial; color:#00756f;margin-left:18mm">GENOMICSLAB    /    BIOLOGICAL STATISTICS</div>',
             footer_template='<div style="font:9px Arial; margin-left:18mm;color:#355264">Study edition · Interactive exercises shown at starting values · Local links available in the website edition &nbsp; &nbsp; <span class="pageNumber"></span> / <span class="totalPages"></span></div>')
    print(output)


def check(page, origin):
    problems = []
    page.on('pageerror',lambda e:problems.append(f'{page.url} {e.stack}'))
    def failed(request):
        if request.url.startswith(origin + '/') and request.resource_type == 'script':
            problems.append(f'{request.url} {request.failure}')
    page.on('requestfailed', failed)
    page.set_default_timeout(4000)
    pages = list(SITE.glob('website/**/*.html'))+[SITE/'index.html']
    for path in pages:
        page.goto(origin+'/'+path.relative_to(SITE).as_posix())
        if path.parent.name == 'public':
            panel = page.locator('[data-reasoning]')
            control = panel.locator('select')
            initial = panel.locator('output').inner_text()
            for index, label in enumerate(control.locator('option').all_text_contents()):
                control.select_option(index=index)
                assert panel.locator('output').inner_text().startswith(label+' · '),path
            responses = set()
            for choice in panel.locator('fieldset button').all():
                choice.click()
                responses.add(panel.locator('[role=status]').inner_text().split('.')[0])
            assert responses == {'Try again','Supported'},path
            assert panel.locator('details').get_attribute('open') is not None
            panel.get_by_text('Reset experiment',exact=True).click()
            assert panel.locator('output').inner_text()==initial
        exercise=page.locator('.gl-number')
        if exercise.count():
            value=exercise.get_attribute('data-answer')
            entry=exercise.locator('input')
            feedback=exercise.locator('[role=status]')
            entry.fill('bad input')
            entry.press('Enter')
            assert 'Enter one number' in feedback.inner_text(),path
            entry.fill('-999')
            entry.press('Enter')
            assert 'Too low' in feedback.inner_text(),path
            exercise.get_by_text('Hint',exact=True).click()
            assert exercise.get_attribute('data-hint') in exercise.inner_text()
            entry.fill(value)
            entry.press('Enter')
            assert 'Correct.' in feedback.inner_text(),path
            exercise.get_by_text('Try again',exact=True).click()
            assert not entry.input_value()
        quiz=page.locator('.gl-quiz')
        if quiz.count():
            answer=json.loads(quiz.get_attribute('data-quiz'))['answer']
            quiz.locator('button').nth(answer).click()
            assert 'Correct.' in quiz.inner_text(),path
        for box in page.locator('.gl-lab').all():
            before=box.locator('.gl-result').inner_text()
            box.locator('input').first.press('ArrowLeft' if box.get_attribute('data-lab')=='cards' else 'End')
            assert before!=box.locator('.gl-result').inner_text(), path
            box.locator('button').click()
            assert before==box.locator('.gl-result').inner_text()
        page.set_viewport_size({'width':375,'height':810})
        if page.evaluate('document.documentElement.scrollWidth>innerWidth+1'):
            problems.append('mobile overflow: '+path.name)
        page.set_viewport_size({'width':1280,'height':850})
    page.goto(origin+'/website/practice.html')
    assert page.locator('.gl-record progress').get_attribute('value')=='14'
    assert page.locator('main a.gl-done').count()==14
    page.evaluate("localStorage.removeItem('genomicslab.practice.v1')")
    page.reload()
    assert page.locator('.gl-record progress').get_attribute('value')=='0'
    page.locator('.gl-record a').click()
    page.wait_for_load_state('load')
    assert page.url.endswith('/practice/01-linux.html')
    page.goto(origin+'/website/glossary.html')
    page.locator('#gl-search').fill('Q30')
    assert page.locator('.gl-terms details:visible').count()==1
    page.goto(origin+'/website/modules/01-linux.html')
    page.get_by_text('Mark complete',exact=True).click()
    page.goto(origin+'/website/learning-path.html')
    assert page.locator('.gl-track progress').get_attribute('value')=='1'
    page.goto(origin+'/website/public/08-transcriptomics.html')
    experiment = page.locator('#drought')
    assert experiment.is_visible()
    output = experiment.locator('output')
    assert '12,523 genes' in output.inner_text()
    experiment.locator('[name=effect]').select_option('2')
    assert '6,991 genes' in output.inner_text()
    experiment.get_by_role('button').click()
    experiment.locator('[name=cutoff]').select_option('0.05')
    assert '727 more' in output.inner_text()
    page.goto(origin+'/website/medical.html')
    colon = page.locator('#colon')
    assert '2,667 genes' in colon.locator('output').inner_text()
    colon.locator('#fc').select_option('2')
    assert '646 genes' in colon.locator('output').inner_text()
    colon.locator('#q').select_option('0.01')
    assert '622 genes' in colon.locator('output').inner_text()
    colon.get_by_role('button').click()
    assert '2,667 genes' in colon.locator('output').inner_text()
    assert not problems,problems
    print('Reader controls and mobile widths checked on',len(pages),'pages.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf',action='store_true')
    args=parser.parse_args()
    with ReaderServer(('127.0.0.1',0),partial(Quiet,directory=SITE)) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        origin=f'http://127.0.0.1:{server.server_port}'
        browser=pw.chromium.launch(channel='chrome',headless=True)
        page=browser.new_page()
        page.route('**/*', lambda route: route.continue_() if route.request.url.startswith(origin+'/') else route.abort())
        check(page, origin)
        if args.pdf:
            from print_practice import print_practice
            print_reader(page,origin)
            print_practice(page,origin)
        browser.close()
        server.shutdown()
