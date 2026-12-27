"""Assemble A4 problems and solutions from the rendered practice pages."""
import html
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def print_practice(page, origin):
    questions=[]
    answers=[]
    for row in json.loads((ROOT/"curriculum.json").read_text()):
        number=row["id"]
        path=Path(row["practice"]).with_suffix(".html")
        page.goto(origin+"/"+path.as_posix())
        intro,prompt,solution,reading=page.locator('main').evaluate("""main=>{
            const copy = main.cloneNode(true);
            copy.querySelectorAll('.anchorjs-link,.gl-download,.code-copy-button').forEach(n=>n.remove());
            copy.querySelectorAll('a').forEach(a=>{
                if(a.href.startsWith(location.origin)) a.removeAttribute('href');
            });
            copy.querySelectorAll('img').forEach(i=>{i.src=i.src;i.loading="eager";});
            const standard = copy.querySelector('#make-a-prediction');
            if (standard) {
                return [copy.querySelector('section.level2').innerHTML,
                        standard.querySelector('p').innerHTML,
                        standard.querySelector('.callout-body').innerHTML,
                        copy.querySelector('#read-the-result').innerHTML];
            }
            const stats=copy.querySelector('#practice-3-plan-the-next-study');
            const paragraphs=stats.querySelectorAll(':scope > p');
            return [paragraphs[0].outerHTML+paragraphs[1].outerHTML,
                    paragraphs[2].innerHTML,stats.querySelector('.callout-body').innerHTML,
                    paragraphs[3].outerHTML];
        }""")
        title=html.escape(row["practice_title"])
        if number=="04":
            title="How many independent observations would you need?"
            reading=f"""<img src="{origin}/results/figures/stats05.png" alt="SE with increasing group sizes">
                <p>Here the two groups share a known standard deviation of 150,000 reads.
                Multiplying the plotted standard error by 1.96 gives the approximate half-width.</p>
                {reading}<p>Try halving the target half-width. The unrounded number per group
                increases fourfold. Apply the rounding rule after the calculation.</p>"""
        heading=f"<h1>{title}</h1>"
        def label(kind):
            return f"<div class='kicker'>{kind} {number} &nbsp; / &nbsp; {html.escape(row['title'])}</div>"
        questions.append(f"""<article>{label("Problem")}{heading}
            {intro}<div class="prompt">{prompt}</div>
            <b>Show the calculation and the unit.</b><div class="rules"></div>
            <b>What conclusion would go beyond these observations?</b><div class="rules"></div>
            <small>Synthetic exercise &nbsp; · &nbsp; Worked answer on page {14+int(number)}</small></article>""")
        answers.append(f"""<article class="answer">{label("Solution")}{heading}
            <div class="prompt">{solution}</div>{reading}</article>""")
    content=''.join(questions+answers)
    css="""
    @page {size:A4; margin:18mm 18mm 17mm}
    * {box-sizing:border-box}
    body {font:11pt/1.44 Arial,sans-serif;color:#16354a;margin:0}
    article+article {break-before:page}
    .kicker {color:#006e68;font-size:10pt;font-weight:bold;letter-spacing:1px;
             border-bottom:1px solid #95c5ba;padding-bottom:7pt}
    h1 {font-size:21pt;line-height:1.12;letter-spacing:-.45pt;margin:12pt 0}
    h2,h3 {font-size:13pt;color:#006963;margin:9pt 0 4pt}
    p {margin:6pt 0}
    a[href] {color:#005e58}
    table {border-collapse:collapse;width:100%;font-size:10pt;margin:12pt 0}
    td,th {padding:4pt 6pt;border-bottom:1px solid #bfd2d9}
    th {background:#e9f0f3;text-align:left}
    .prompt {background:#e8f5ef;padding:10pt 12pt;border-left:3pt solid #007c77;
             margin:12pt 0 15pt}
    .prompt p {margin:0}
    .rules {height:30mm;margin:0 0 4mm;background:repeating-linear-gradient(white 0,white 8.7mm,#bccfd2 8.75mm,#bccfd2 9mm)}
    small {color:#366077}
    .answer {font-size:10.4pt;line-height:1.36}
    figure,figure p {margin:0}
    img {display:block;width:100%;height:68mm;object-fit:contain}
    figcaption {color:#36576b;font-size:9pt;margin:4pt 0}
    pre {white-space:pre-wrap;overflow-wrap:anywhere;font-size:9pt;background:#edf2f5;padding:6pt}
    """
    page.set_content(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>GenomicsLab practice book</title><style>{css}</style><body>{content}</body></html>')
    page.evaluate("async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode()))}")
    destination=ROOT / "output/pdf/practice.pdf"
    destination.parent.mkdir(parents=True,exist_ok=True)
    page.pdf(path=str(destination),print_background=True,prefer_css_page_size=True,
             display_header_footer=True,header_template='<span></span>',
             footer_template='<div style="margin-left:18mm;font:10px Arial;color:#246061">GENOMICSLAB &nbsp; / &nbsp; PRACTICE BOOK &nbsp; · &nbsp; <span class="pageNumber"></span> / <span class="totalPages"></span></div>')
    print(destination)
