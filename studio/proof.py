"""Make a vector proof of the actual garment artwork with Inkscape and pdfunite."""
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from math import cos, sin, radians
from xml.sax.saxutils import escape

art = Path(__file__).resolve().parents[1] / 'public/artwork'
red, ink, gray = '#a01846', '#17181c', '#595961'


def text(x, y, body, size=17, color=ink, weight=400, anchor='start'):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
            f'fill="{color}" font-weight="{weight}">{escape(body)}</text>')


def block(x, y, w, h, color):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>'


def artwork(code, transform):
    source = (art / f'{code}.svg').read_text()
    inner = source.split('>', 1)[1].rsplit('</svg>', 1)[0]
    return f'<g fill="white" transform="{transform}">{inner}</g>'


def sheet(i, heading, subtitle):
    return ['<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" '
            'viewBox="0 0 840 1188" font-family="Noto Sans CJK KR">',
            block(0, 0, 840, 1188, 'white'),
            text(62, 65, 'HANBOM    /    EMBROIDERY', 16, red, 700),
            text(778, 65, f'0{i}    /    04', 16, gray, anchor='end'),
            block(62, 83, 716, 1.5, ink),
            text(62, 151, heading, 40, ink, 700),
            text(63, 194, subtitle, 19, gray),
            block(62, 1100, 716, 1, '#c8c8ce'),
            text(62, 1138, '한봄고 3D 교복실    /    제품 사진을 바탕으로 다시 그린 비공식 도안', 15, gray),
            text(778, 1138, '비례 확인용', 15, gray, anchor='end')]


def pages():
    for i, code, title, subtitle, color, title2, note in [
        (1, 'council', '학생자치회 과잠', '블랙 등판    /    학생자치회 전용', '#111115',
         '원형 문장과 월계수', '영문 사이의 점 두 개와 마주 보는 월계수 가지, 꽃 아래의 작은 1980을 확인할 수 있다.'),
        (2, 'school', '크림슨 학잠', '크림슨 등판    /    전교생용', '#68101e',
         '방패형 교표', '방패 안에는 꽃과 개교 연도 1980을 넣었다. 교표 아래에 학교 영문명을 필기체로 배치했다.')]:
        page = sheet(i, title, subtitle)
        page += [block(62, 230, 716, 729, color),
                 artwork(code, 'translate(100 266) scale(2) translate(-360 -940)'),
                 text(62, 1014, title2, 22, ink, 700), text(62, 1058, note, 17, gray)]
        yield page

    page = sheet(3, '가슴과 소매', '착용자 기준    /    학잠과 학생자치회 과잠에 공통으로 들어가는 장식')
    page += [artwork('details', 'translate(62 241) scale(1.11875)'),
             text(62, 776, '왼쪽 가슴', 22, ink, 700), text(420, 776, '오른쪽 소매', 22, ink, 700),
             text(62, 816, '흰색 H에 은회색 테두리를 둘렀다.', 17, gray),
             text(420, 816, '흰색 소매에 진분홍 교표를 수놓았다.', 17, gray),
             text(62, 895, '왼쪽 소매', 22, ink, 700),
             text(62, 935, '제품도에 표시된 25를 기본으로 하고 상세도의 24도 별도 물체로 만들었다.', 17, gray),
             text(62, 1000, '3D 모델의 평면 기준 치수', 19, red, 700),
             text(62, 1042, '가슴 H   75.52 × 87.32 mm           연도 숫자 높이   55 mm           숫자 테두리 폭   1.6 mm', 17)]
    yield page

    page = sheet(4, '원형 문장 작도', '제품 상세도 819 × 2048 좌표계    /    원의 중심 (520, 1126)')
    page += [block(62, 235, 716, 615, '#111115'),
             '<defs><clipPath id="focus"><circle cx="420" cy="542" r="283"/></clipPath></defs>',
             '<g clip-path="url(#focus)">', artwork('council', 'translate(420 542) scale(3) translate(-520 -1126)'), '</g>']
    cyan = '#61f2e4'
    page.append(f'<g fill="none" stroke="{cyan}" stroke-width="1.6" stroke-dasharray="6 6">')
    for angle in [0, 30, 150, 180]:
        t = radians(angle)
        page.append(f'<path d="M420 542 L{420+290*cos(t)} {542+290*sin(t)}"/>')
    page += ['<circle cx="420" cy="542" r="209.4"/></g>',
             f'<circle cx="420" cy="542" r="4" fill="{cyan}"/>',
             text(91, 528, '180°', 18, cyan, 700), text(680, 716, '120°', 18, cyan, 700),
             text(62, 906, '교표의 동심원', 22, ink, 700),
             text(62, 946, '바깥쪽부터 반지름은 86.3, 83, 59.6이다. 청록색 점선은 반지름 69.8인 문자 중심선이다.', 17, gray),
             text(62, 1000, '영문의 각도와 간격', 22, ink, 700),
             text(62, 1042, '학교명은 위쪽 180°, 학생자치회는 아래쪽 120°에 맞췄다. 두 구분점은 빈 구간에 놓인다.', 17, gray)]
    yield page


if __name__ == '__main__':
    with TemporaryDirectory() as folder:
        files = []
        for n, page in enumerate(pages()):
            src = Path(folder) / f'{n}.svg'
            src.write_text(''.join(page) + '</svg>')
            files.append(src.with_suffix('.pdf'))
            run(['inkscape', src, '-o', files[-1]], check=True)
        run(['pdfunite', *files, art / 'Hanbom.pdf'], check=True)
