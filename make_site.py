#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-12-09 사이트 개편 빌더.

1) index.html(루트)에 공통 수정 CSS·문구·프롬프트 300dpi 문구를 1회 적용한다(재실행해도 안전).
2) 루트에서 헤드/CSS/스텝/팁/스토어 섹션/스크립트를 그대로 가져와
   /homeparty/ /ornament/ /snow/ /peephole/ /santa3cut/ 5개 전용 페이지를 만든다.
"""
import base64
import io
import pathlib
import re

from PIL import Image

ROOT = pathlib.Path(__file__).parent
WS = ROOT.parent.parent
SRC = ROOT / "index.html"

# ────────────────────────── 1. 루트 공통 수정 ──────────────────────────

CSS_MARK = "/* ═════ 2026-12-09 공통 수정 ═════ */"

SITE_CSS = CSS_MARK + """
  /* ① 프롬프트 복사 버튼과 같은 고대비 강조 — 인쇄 섹션으로 내려가는 버튼 */
  .scroll-cta{
    gap: 9px;
    margin: 14px 0 0;
    padding: 17px 14px;
    background: linear-gradient(180deg, var(--burgundy-l), var(--burgundy));
    border: 1px solid rgba(201,165,116,.65);
    border-radius: 4px;
    color: #FBF1E2;
    font-size: 15px;
    font-weight: 800;
    line-height: 1.35;
    letter-spacing: -0.01em;
    text-shadow: 0 1px 0 rgba(0,0,0,.2);
    box-shadow: 0 3px 0 rgba(74,20,32,.38), 0 10px 20px rgba(74,20,32,.18);
  }
  .scroll-cta .scroll-emoji{ font-size: 16px; }
  .scroll-cta svg{ width: 15px; height: 15px; color: #F6E3C4; }
  .scroll-cta:hover, .scroll-cta:focus-visible{
    border-color: var(--gold-l);
    box-shadow: 0 3px 0 rgba(74,20,32,.38), 0 12px 24px rgba(74,20,32,.28);
  }

  /* ② 스토어 안내 문구(아이 기념일·100일…) — 더 굵고 조금 크게 */
  .cta-lede{
    font-size: 13.5px;
    font-weight: 700;
    line-height: 1.8;
    color: #F1E2CA;
  }
  .cta-lede b{ font-weight: 800; white-space: normal; }

  /* ③ 덕담카드 정식 출시 배지 */
  .store-card .card-badge{
    background: rgba(201,165,116,.16);
    border: 1px solid rgba(201,165,116,.72);
    color: #F6E3C4;
    font-weight: 800;
  }
"""


def jpeg_uri(path, width=600, quality=84) -> str:
    """이미지 파일 → data URI. (apply_site_updates에서 쓰므로 먼저 정의)"""
    im = Image.open(path).convert("RGB")
    h = round(im.height * width / im.width)
    im = im.resize((width, h), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def apply_site_updates(html: str) -> str:
    if CSS_MARK not in html:
        i = html.index("</style>")
        html = html[:i] + SITE_CSS + html[i:]

    # 덕담카드: 출시 전 문구 → 정식 출시
    html = html.replace(
        '<span class="card-badge">정식 출시 준비 중 · 카톡으로 문의주세요</span>',
        '<span class="card-badge">정식 출시 · 바로 구매 가능</span>',
    )
    html = html.replace(
        '<p class="cta-note">돌잔치 덕담카드는 정식 출시 준비 중이에요. 카톡으로 먼저 문의해 주시면 가장 빠르게 안내드립니다.</p>',
        '<p class="cta-note">돌잔치 덕담카드도 정식 출시되어 스마트스토어에서 바로 구매하실 수 있어요.</p>',
    )

    # 덕담카드 카톡 버튼 아래 안내 문구 삭제 (2026-12-09 요청)
    html = re.sub(
        r'\s*<p class="cta-note">돌잔치 덕담카드도 정식 출시되어[^<]*</p>',
        "", html,
    )

    # 덕담카드 카드 썸네일: 텍스트 자리표시자 → 스마트스토어 새 대표사진
    deck_uri = jpeg_uri(ROOT / "img-src" / "deck-new.jpg", 600, 84)
    html = re.sub(
        r'(<a class="store-card store-card--wide" href="https://mkt\.shopping\.naver\.com/link/6b068e664905c31ea236bc7e"[^>]*>\s*<img class="thumb" src=")[^"]+(")',
        lambda m: m.group(1) + deck_uri + m.group(2),
        html,
    )

    # AI 사진 인쇄 상품(13934611893) 카드 — PRINT IT 목록 맨 위(2단 전체 폭)
    if "store-card--ai" not in html:
        ai_uri = jpeg_uri(ROOT / "img-src" / "ai-print.jpg", 600, 84)
        ai_card = (
            '\n      <a class="store-card store-card--wide store-card--ai" '
            'href="https://mkt.shopping.naver.com/link/6b1a02007b68d769a6a0f1cc" '
            'target="_blank" rel="noopener">\n'
            f'        <img class="thumb" src="{ai_uri}" width="600" height="600" '
            'alt="AI 사진 인쇄 포스터 — 제미나이·챗GPT 사진 300DPI 업스케일 인쇄">\n'
            '        <span class="card-text">\n'
            '          <span class="card-name">AI 사진 인쇄 포스터</span>\n'
            '          <span class="card-badge">프롬프트로 만든 AI 사진 인쇄</span>\n'
            '          <span class="card-meta">A4 7,900원 · A3 11,900원 · 300DPI 업스케일</span>\n'
            '        </span>\n'
            '        <svg class="card-arrow" viewBox="0 0 16 16" fill="none" aria-hidden="true">'
            '<path d="M6 3.5 10.5 8 6 12.5" stroke="currentColor" stroke-width="1.4" '
            'stroke-linecap="round" stroke-linejoin="round"/></svg>\n'
            '      </a>'
        )
        html = re.sub(
            r'(<div class="store-cards">\s*<!-- \[SMART STORE PRODUCTS\][^>]*?-->)',
            lambda m: m.group(1) + ai_card, html, count=1,
        )
        html = html.replace("[SMART STORE PRODUCTS] 상품 5종", "[SMART STORE PRODUCTS] 상품 6종")

    # AI 사진 인쇄 카드 링크는 판매자 마케팅 링크로 고정 (2026-12-10 발급)
    html = html.replace(
        'href="https://smartstore.naver.com/thisisforyou_poster/products/13934611893"',
        'href="https://mkt.shopping.naver.com/link/6b1a02007b68d769a6a0f1cc"',
    )

    # 기존 두 프롬프트 끝에 300 DPI 문구 추가
    def add_dpi(m):
        body = m.group(2)
        if "Print quality: 300 DPI" in body:
            return m.group(0)
        body = body.rstrip() + "\n\nPrint quality: 300 DPI, ultra-high-resolution, sharp fine detail, suitable for A3 print."
        return m.group(1) + body + "</script>"

    html = re.sub(
        r'(<script type="text/plain" id="prompt-(?:home|ornament)">)(.*?)</script>',
        add_dpi, html, flags=re.S,
    )
    return html


# ────────────────────────── 2. 공통 조각 추출 ──────────────────────────

src = apply_site_updates(SRC.read_text(encoding="utf-8"))
SRC.write_text(src, encoding="utf-8")
s = src


def between(text, start, end, include_end=True):
    i = text.index(start)
    j = text.index(end, i)
    return text[i:j + len(end)] if include_end else text[i:j]


head_css = between(s, "<style>", "</style>")
hero_svg = between(s, '<svg class="ornament-top"', "</svg>")
steps = between(s, '<section class="steps">', "</section>")
tips = between(s, '<section class="tips">', "</section>")
cta = between(s, '<section class="cta" id="print-it">', "</section>")
js = between(s, "<script>\n(function ()", "</script>")


def prompt_body(tag):
    start = s.index(tag) + len(tag)
    return s[start:s.index("</script>", start)].strip()


PROMPTS = {
    "prompt-home": prompt_body('<script type="text/plain" id="prompt-home">'),
    "prompt-ornament": prompt_body('<script type="text/plain" id="prompt-ornament">'),
}

# ────────────────────────── 3. 새 프롬프트 3종(+산타/루돌프) ──────────────────────────

LIKENESS = (
    "Keep the uploaded original photo's child exactly as they are. Preserve them, with no artificial "
    "beautification and no cosmetic, plastic-surgery-style retouching: the exact look in their eyes, "
    "the bridge and shape of their nose, the corners of their mouth, their jawline and cheek line, their "
    "face shape and their natural proportions, their natural skin texture and skin tone, and their hair "
    "texture and hairstyle — all exactly as in the original photo. Do not replace them with a "
    "similar-looking different child and do not idealize or slim their features: this must read as "
    "this same child themselves, not a prettier version of them. The face is small in the frame but "
    "must still clearly read as the same child."
)

DPI = "Print quality: 300 DPI, ultra-high-resolution, sharp fine detail, suitable for A3 print."

SNOW_COMMON_1 = """Edit this photo into a brand-new scene. Keep the child's face exactly the same — identical facial features, eyes, nose, mouth, face shape, skin tone and hairstyle — the same child, no beautifying, no change of age.

New scene: a WIDE FULL-BODY SHOT TAKEN FROM FAR AWAY, much further back than a normal portrait — like a quiet 35mm landscape frame where the place matters more than the person. The child sits far off in the LOWER-MIDDLE of the frame, small, complete from the top of the hood down to the boots, occupying about one quarter of the picture height, knees drawn up, body turned slightly toward the camera. All around and above the child is nothing but an enormous, wide, empty snowfield and a pale grey-white overcast sky — long empty white snow in every direction, plenty of quiet negative space, the child a tiny tender figure alone inside the vast snow. The horizon line sits high, in the upper quarter of the frame. Do NOT come closer: no close-up, no mid shot, no cropped feet, the whole body and a large amount of empty snow must be visible.

The scene is completely clean and empty: pure creamy-white snow and pale grey-white sky only, NO distant treeline, NO brown field edge, NO fence, NO road, NO buildings, nothing else.
"""

SNOW_COMMON_2 = """
Just beside the child, a small handmade snowman scaled to the child: EXACTLY TWO snowballs — one large rounded bottom ball and one clearly smaller round head ball resting on top of it, two tiny black coal eyes, a small orange carrot nose, no arms, no third ball.

Light: flat, fully diffused overcast winter daylight, no sun, no hard shadows, everything soft and even; the snow creamy white, the sky pale grey-white, no dark areas anywhere in the frame.

Look: an unedited Leica 35mm / 50mm analog FILM photograph — quiet, premium, understated. Natural muted film colors, matte low-contrast highlights, clean creamy whites and soft light greys, gentle highlight rolloff, delicate natural film grain, slight optical softness toward the frame edges, calm editorial winter mood. Absolutely NO Y2K look: NO direct flash, NO flash glare, NO dark vignette, NO black corners, NO heavy contrast, NO oversaturation, NO HDR crispness, NO digital over-sharpening, NO blue color cast. No text, no watermark. Output: 3:4 vertical portrait."""

SNOW_SANTA = LIKENESS + "\n\n" + SNOW_COMMON_1 + """
Wardrobe: a vintage SANTA suit — deep warm crimson red velvet jacket with thick fluffy white fur trim on the collar, cuffs and hem, a matching red velvet santa hood pulled over the head with a big soft white fur pompom, cream cable-knit mittens, cream knit leggings, white snow boots.
""" + SNOW_COMMON_2 + "\n\n" + DPI

SNOW_RUDOLPH = LIKENESS + "\n\n" + SNOW_COMMON_1 + """
Wardrobe: a cozy cocoa-brown fleece reindeer hooded jumpsuit with small soft brown felt antlers on the hood, a round red felt reindeer nose on the front of the hood, a chunky red-and-white checked wool scarf around the neck, soft brown fleece boots.
""" + SNOW_COMMON_2 + "\n\n" + DPI

PEEPHOLE = LIKENESS + """

Edit the uploaded photo into a REAL FISHEYE DOOR-PEEPHOLE PORTRAIT.

COMPOSITION: the round brass-and-metal viewer rim sits dead centre of the 3:4 vertical frame and fills most of it, with a dim wooden door visible around the rim. The child's head is dead centre of the circle — upright and frontal, no head tilt, camera exactly at eye level, the child looking straight into the lens. Everything behind the child bends in a convex fisheye arc.

PROPORTION LOCK: keep the child's real face proportions exactly as in the photo — the same size and shape of eyes, the same nose length and bridge height, the same cheek fullness, the same jawline and chin length, the same mouth size, the same age. Do not widen or enlarge the eyes, do not slim the face, do not lengthen the chin, do not make the child prettier or older.

SCENE: a snowy European brick front porch at night — the arched wooden door right behind the child, a fir wreath with a red velvet bow, a warm porch lantern to the right, string lights along the brick and eaves, wrapped gift boxes on the snow to the right, a small lit Christmas tree, light falling snow, cold blue night beyond the warm light.

WARDROBE: a red velvet santa hat with white fur trim sitting back so the fringe shows, a red knitted scarf, a cream knit sweater.

LOOK: a Y2K point-and-shoot flash photograph taken through a real peephole optic — direct on-camera flash, glossy highlight on the skin, warm amber porch light against cold blue snow, fine film grain, punchy contrast, gentle vignette at the far corners, photorealistic. No text, no watermark. Output: 3:4 vertical.

""" + DPI

SANTA3CUT = LIKENESS + """

Edit the uploaded studio portrait into a VINTAGE PHOTO BOOTH STRIP mounted inside a WIDE MATTE BLACK OUTER FRAME.

FRAME: a broad, even, completely flat matte black border surrounds the whole strip — roughly 8% of the image width on the left and right and 6% at the top and bottom — like a real photo-booth strip mounted on black card. No bevel, no shine, no texture, no rounded corners, no text on the frame.
Inside the black frame: exactly three equal landscape cells stacked vertically, separated only by thin black horizontal lines, filling the frame edge to edge. Whole print is 3:4 vertical.

SAME CHILD IN EVERY CELL: the very same child as in the uploaded portrait — the same face shape, the same eye size and eye shape, the same eyebrows, the same nose and nose bridge, the same mouth, the same cheek fullness, the same chin and jawline, the same hair and fringe, the same age. Do NOT slim the face, do NOT lengthen the chin, do NOT widen or enlarge the eyes, do NOT make the child a prettier or older child. Only the expression changes from cell to cell.

FRAMING in every cell: the head FILLS the cell — the top of the santa hat is cut off by the top edge of the cell, the chin sits close to the bottom edge, and only a narrow strip of the cream cable-knit shoulders shows at the very bottom. No wide empty background above the head, no chest visible.

WARDROBE: a real red velvet SANTA HAT worn properly on the head — thick white fur brim sitting across the forehead just above the eyebrows, the soft red velvet cone with a white fur pompom flopping to one side — over a cream cable-knit sweater.
NOSE: on the tip of the nose in EVERY cell sits a BIG PERFECTLY ROUND cherry-red REINDEER POMPOM NOSE: a true sphere, equal width and height, about one third of the child's face width, bulging forward out of the face, smooth soft matte-felt surface with a gentle sheen and a soft contact shadow, sitting on top of and completely covering the real nose — no nostrils and no nose tip visible. The face is completely BARE: no beard, no moustache, no white fur anywhere on the chin, jaw, cheeks, upper lip or neck.

EXPRESSIONS, top to bottom: 1) a big joyful open-mouthed laugh with the teeth showing and the eyes crinkled but still open enough to show the dark pupils; 2) a playful wink — one eye squeezed shut, the other eye open and looking into the camera — with the tip of the tongue out; 3) cheeks puffed out with the lips pressed together and the eyes open, looking into the camera.

BACKGROUND inside the cells: a plain warm OLIVE-CREAM seamless studio paper — a muted greenish beige, not yellow, not orange — with one soft shadow falling to one side.
LOOK: vintage photo booth print — warm 1970s colour grade, soft studio flash, fine film grain, crisp detail. No text, no numbers, no watermark.

""" + DPI

SNOWHEART = LIKENESS + """

Edit the uploaded photo into a HEART-SHAPED SNOW WINDOW PORTRAIT — the child looks down through a heart cut cleanly through a thick wall of snow, against a brilliant blue winter sky.

COMPOSITION: the heart-shaped snow opening sits EXACTLY in the centre of the 3:4 vertical frame, both horizontally and vertically, at a medium-large size (about 55% of the frame height) — never small, never a narrow slot. A thick band of white snow fills all four borders: a wide band above the two round lobes of the heart, wide snow on the left and right, and a thick bank below the pointed tip, so the heart is fully surrounded by snow on every side.

THE CHILD IN THE OPENING: the child stands behind the thick snow wall, on the far side of it, so the crisp cut snow rim of the heart passes slightly IN FRONT of the shoulders and the sides of the jacket and the very bottom of the heart stays partly covered by the near snow edge — never paste the child in front of the snow. Head, shoulders and the top of the padded jacket sit comfortably inside the opening with clear blue sky around them, one step further from the lens than a close-up: the face is about a quarter of the frame width.

PROPORTION LOCK: keep the child's real face proportions exactly as in the photo — the same size and shape of eyes, the same nose length and bridge height, the same cheek fullness, the same jawline and chin length, the same mouth size, the same age. Do not widen or enlarge the eyes, do not slim the face, do not lengthen the chin, do not make the child prettier or older.

CAMERA ANGLE: the camera is clearly LOWER than the child, tucked low inside the snow bank below the heart opening, so the child leans forward over the top edge of the heart and looks DOWN into the lens, seen slightly from below: the chin dips gently toward the chest, the brow line comes forward, the fringe falls forward, the eyes angle down at the low lens without changing their shape or look, and the mouth is in a happy broad open-mouth laugh. The face stays frontal — not in profile, not tilted sideways — so every feature still reads exactly as in the uploaded photo; the downward tilt is only gentle, ten to fifteen degrees.

SNOW SURFACE: real packed powder snow — matte, granular and slightly uneven, with fine crystalline sparkle where the sun grazes it, tiny shadows in the pits of the surface, small clumps and crumbs along the cut edge of the heart. Natural photographic snow: NOT glossy, NOT creamy or frosting-like swirls, no plastic shine, and no glowing white halo traced around the rim of the heart. A few loose snow crystals drift in the air.

BACKGROUND: behind the child a brilliant, clear, vivid BLUE winter sky — deep cyan-cerulean, crisp clean air, bright midday winter sunlight — with a couple of snow-laden tips of dark evergreen branches curling into the top corners inside the heart and a few snowflakes glinting. Absolutely no grey, no overcast white sky, no fog, no cloud cover.

WARDROBE: cosy winter clothes — a soft padded quilted winter jacket, a plain chunky knitted beanie with NO fur trim and NO fur-lined hood, and a thick knitted scarf around the neck. The hair must stay exactly as in the photo under and around the hat — no extra curls, no pigtails, no side puffs, no fur clumps beside the face.

LOOK: a real snapshot, as if taken on an iPhone or 35mm film by a parent — natural bright winter daylight on the face, true photorealistic skin texture, gentle shallow depth of field with the foreground snow rim very slightly soft and the face in sharp focus, fine film grain, honest colour. No text, no watermark, no border, no frame graphic. Output: 3:4 vertical portrait.

""" + DPI

PROMPTS.update({
    "prompt-snow-santa": SNOW_SANTA,
    "prompt-snow-rudolph": SNOW_RUDOLPH,
    "prompt-peephole": PEEPHOLE,
    "prompt-santa3cut": SANTA3CUT,
    "prompt-snowheart": SNOWHEART,
})

# ────────────────────────── 4. 이미지 → data URI ──────────────────────────


def data_uri(path: pathlib.Path, width=800, quality=84) -> str:
    im = Image.open(path).convert("RGB")
    h = round(im.height * width / im.width)
    im = im.resize((width, h), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def fig(path, alt, cap):
    src = WS / path
    with Image.open(src) as _im:
        w_px, h_px = _im.size
    w = 800
    h = round(h_px * w / w_px)
    uri = data_uri(src)
    return (
        f'<figure>\n'
        f'          <img src="{uri}" width="{w}" height="{h}" alt="{alt}" loading="lazy">\n'
        f'          <figcaption>{cap}</figcaption>\n'
        f'        </figure>'
    )


def shots(*items):
    cls = "shots shots--single" if len(items) == 1 else "shots"
    return f'<div class="{cls}">\n        ' + "\n        ".join(fig(*it) for it in items) + "\n      </div>"


USAGE = ('<div class="usage">\n'
         '        <svg viewBox="0 0 16 16" fill="none" aria-hidden="true"><circle cx="8" cy="8" r="6.4" stroke="currentColor" stroke-width="1.2"/><path d="M8 7.2v4M8 4.6v.9" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"/></svg>\n'
         '        <span><b>사용법</b> 제미나이 앱 → 사진 첨부 → 아래 프롬프트 복사해서 붙여넣기</span>\n'
         '      </div>')

SCROLL_CTA = ('<a class="scroll-cta" href="#print-it" data-scroll-to="print-it">\n'
              '        <span class="scroll-emoji" aria-hidden="true">✨</span>\n'
              '        <span>만든 AI 사진, 더 예쁘게 간직하는 법 보기</span>\n'
              '        <svg viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M8 3v9M4.5 8.5 8 12l3.5-3.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>\n'
              '      </a>')

COPY_ICON = ('<svg viewBox="0 0 16 16" fill="none" aria-hidden="true"><rect x="5.2" y="5.2" width="8" height="8.4" rx="1.4" stroke="currentColor" stroke-width="1.3"/><path d="M10.8 5.2V3.8A1.4 1.4 0 0 0 9.4 2.4H3.8A1.4 1.4 0 0 0 2.4 3.8v5.6a1.4 1.4 0 0 0 1.4 1.4h1.4" stroke="currentColor" stroke-width="1.3"/></svg>')


def prompt_card(label, prompt_id, short):
    return f'''<div class="prompt-card">
        <div class="prompt-head">
          <span class="label">{label}</span>
          <span class="hint">영문 그대로 붙여넣기</span>
        </div>
        <pre class="prompt-preview" data-prompt="{prompt_id}" id="preview-{short}"></pre>
        <div class="prompt-actions">
          <button class="copy-btn" type="button" data-copy="{prompt_id}">
            {COPY_ICON}
            <span class="copy-label">프롬프트 복사하기</span>
          </button>
          <button class="more-btn" type="button" data-toggle="preview-{short}" aria-expanded="false">전체 보기</button>
        </div>
      </div>'''


TEMPLATE = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#4A1420">
<meta property="og:title" content="{og_title}">
<meta property="og:description" content="{og_desc}">
<meta property="og:type" content="website">
<link rel="canonical" href="{url}">
<meta property="og:site_name" content="너를위한포스터">
<meta property="og:locale" content="ko_KR">
<meta property="og:url" content="{url}">
<meta property="og:image" content="https://thisisforyouposter.github.io/og-thumb.jpg">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="너를위한포스터 · {og_alt}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{og_title}">
<meta name="twitter:description" content="{og_desc}">
<meta name="twitter:image" content="https://thisisforyouposter.github.io/og-thumb.jpg">
<meta name="twitter:image:alt" content="너를위한포스터 · {og_alt}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;500;700&family=Noto+Serif+KR:wght@500;600;700&display=swap" rel="stylesheet">
{css}
</head>
<body>
<main class="page">

  <!-- ───────────── HEADER ───────────── -->
  <header class="hero">
    {hero_svg}
    <p class="eyebrow">너를위한포스터 · AI PHOTO PROMPT</p>
    <p class="concept-tag">{tag}</p>
    <h1>{h1}</h1>
    <p class="lede">{lede}</p>
    <div class="hero-rule"><span>✦</span></div>
  </header>

{steps}

  <section class="features" id="features">
    <div class="section-head">
      <span class="section-kicker">{kicker}</span>
      <h2 class="section-title">{section_title}</h2>
      <p class="section-sub">{section_sub}</p>
    </div>

{tabs}
{body}
  </section>

{tips}

{cta}

  <!-- ───────────── FOOTER ───────────── -->
  <footer>
    <div class="brand">너를위한포스터</div>
    <div>너를위한포스터 · This is for you</div>
    <div class="small">© 2026 너를위한포스터. All rights reserved.</div>
  </footer>
</main>

<div class="toast" id="toast" role="status" aria-live="polite"></div>

<!-- 프롬프트 원문 (복사 버튼이 이 내용을 그대로 복사합니다) -->
{prompt_scripts}

{js}
</body>
</html>
"""

EXTRA_CSS = """
<style>
  /* 샘플 사진이 한 장인 페이지: 폴라로이드 한 장을 폭 전체로 */
  .shots.shots--single{ grid-template-columns: 1fr; }
  .shots.shots--single figure{ transform: rotate(-.4deg); }
  .concept-tag{
    display: inline-block;
    margin: 0 0 12px;
    padding: 4px 11px;
    font-size: 9.5px;
    letter-spacing: .22em;
    text-transform: uppercase;
    color: var(--gold-l);
    border: 1px solid rgba(201,165,116,.4);
    border-radius: 999px;
  }
</style>
"""


def scripts(ids):
    out = []
    for pid in ids:
        out.append(f'<script type="text/plain" id="{pid}">{PROMPTS[pid]}</script>')
    return "\n\n".join(out)


def build(slug, cfg):
    body = cfg["body"]
    if "<div class=\"panel" not in body:
        body = "\n    " + body.replace("\n      ", "\n    ")
    html = TEMPLATE.format(
        css=head_css + EXTRA_CSS,
        hero_svg=hero_svg,
        steps=steps,
        tips=tips,
        cta=cta,
        js=js,
        tabs=cfg.get("tabs", ""),
        body=body,
        prompt_scripts=scripts(cfg["prompts"]),
        **{k: v for k, v in cfg.items() if k not in ("body", "tabs", "prompts")},
    )
    out = ROOT / slug / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"{out.relative_to(WS)}  {len(html):,} bytes  prompts={len(cfg['prompts'])}")


# ────────────────────────── 5. 페이지 정의 ──────────────────────────

# /homeparty/ · /ornament/ 은 기존 페이지의 샘플 사진(베이스64)을 그대로 쓴다.
def existing_shots(panel_id, next_marker):
    block = between(s, f'<div class="panel is-active" id="{panel_id}"' if panel_id == "panel-party"
                    else f'<div class="panel" id="{panel_id}"', next_marker)
    return between(block, '<div class="shots">', "</div>")


shots_party = existing_shots("panel-party", "\n    </div>\n\n    <!-- ② 오너먼트 -->")
shots_ornament = existing_shots("panel-ornament", "\n    </div>\n  </section>")

build("homeparty", dict(
    title="너를위한포스터 · Y2K 유럽 빈티지 홈파티 스냅 | 크리스마스 AI 사진 프롬프트",
    desc="아이 사진 한 장으로 만드는 Y2K 유럽 빈티지 크리스마스 홈파티 스냅. 제미나이(Gemini)에 사진을 올리고 프롬프트를 복사해 붙여넣기만 하세요. 너를위한포스터.",
    og_title="Y2K 유럽 빈티지 홈파티 스냅 · 크리스마스 AI 프롬프트",
    og_desc="촛불 켜진 유럽 빈티지 응접실, 트리 앞 플래시 스냅. 사진 한 장 + 프롬프트 한 번이면 끝.",
    og_alt="Y2K 유럽 빈티지 홈파티 스냅 예시 화보",
    url="https://thisisforyouposter.github.io/homeparty/",
    tag="CONCEPT 01 · HOME PARTY",
    h1="Y2K 유럽 빈티지<br><em>홈파티</em> 스냅",
    lede="촛불이 켜진 유럽 빈티지 응접실, 트리 앞에서 친구가 찍어준 듯한 플래시 스냅. 아이 사진 한 장을 올리고 아래 프롬프트를 그대로 붙여넣으면 완성됩니다.",
    kicker="CONCEPT 01",
    section_title="Y2K 유럽 빈티지 홈파티 스냅",
    section_sub="이 페이지에서는 홈파티 컨셉 하나만 담았어요.",
    body=shots_party + "\n\n      " + USAGE + "\n\n      " + prompt_card("PROMPT · HOME PARTY", "prompt-home", "home")
    + "\n\n      " + SCROLL_CTA,
    prompts=["prompt-home"],
))

build("ornament", dict(
    title="너를위한포스터 · 유리 구슬 트리 오너먼트 산타 | 크리스마스 AI 사진 프롬프트",
    desc="아이 사진 한 장으로 만드는 유리 구슬 트리 오너먼트 산타 화보. 제미나이(Gemini)에 사진을 올리고 프롬프트를 복사해 붙여넣기만 하세요. 너를위한포스터.",
    og_title="유리 구슬 트리 오너먼트 산타 · 크리스마스 AI 프롬프트",
    og_desc="트리에 매달린 커다란 유리 오너먼트 속, 볼록 거울처럼 비치는 아이 얼굴. 사진 한 장 + 프롬프트 한 번이면 끝.",
    og_alt="유리 구슬 트리 오너먼트 산타 예시 화보",
    url="https://thisisforyouposter.github.io/ornament/",
    tag="CONCEPT 02 · ORNAMENT",
    h1="유리 구슬 트리<br><em>오너먼트</em> 산타",
    lede="트리에 매달린 커다란 유리 오너먼트 속, 볼록 거울처럼 비치는 아이 얼굴. 사진 한 장을 올리고 아래 프롬프트를 그대로 붙여넣으면 완성됩니다.",
    kicker="CONCEPT 02",
    section_title="Y2K 유럽 빈티지 산타 오너먼트",
    section_sub="이 페이지에서는 오너먼트 컨셉 하나만 담았어요.",
    body=shots_ornament + "\n\n      " + USAGE + "\n\n      " + prompt_card("PROMPT · ORNAMENT", "prompt-ornament", "ornament")
    + "\n\n      " + SCROLL_CTA,
    prompts=["prompt-ornament"],
))


def panel(pid, active, kicker, title, desc, shots_html, label, prompt_id, short):
    cls = "panel is-active" if active else "panel"
    return f'''<div class="{cls}" id="{pid}" role="tabpanel" aria-labelledby="tab-{pid.replace("panel-", "")}" tabindex="0">
      <p class="feature-kicker">{kicker}</p>
      <h3 class="feature-title">{title}</h3>
      <p class="feature-desc">{desc}</p>

      {shots_html}

      {USAGE}

      {prompt_card(label, prompt_id, short)}

      {SCROLL_CTA}
    </div>'''


snow_tabs = '''<div class="tabs" role="tablist" aria-label="버전 선택">
      <button class="tab is-active" id="tab-santa" role="tab" aria-selected="true" aria-controls="panel-santa" tabindex="0">
        <span class="tab-no">①</span>산타 버전
      </button>
      <button class="tab" id="tab-rudolph" role="tab" aria-selected="false" aria-controls="panel-rudolph" tabindex="-1">
        <span class="tab-no">②</span>루돌프 버전
      </button>
    </div>'''

snow_body = panel(
    "panel-santa", True, "CONCEPT 03 · SANTA", "눈밭 위 산타 원거리 풀샷",
    "광활한 눈밭 저 멀리, 산타 옷을 입은 작은 아이 하나와 2단 눈사람. 라이카 필름 톤의 조용한 원거리 풀샷.",
    shots(("attachments/2026-12-09/IMG_8149-de48120fcfc5474998a5ceeaa9498122.jpg", "눈밭 라이카 필름 산타 원거리 풀샷 예시", "산타 버전"),),
    "PROMPT · SNOW SANTA", "prompt-snow-santa", "snow-santa",
) + "\n\n    " + panel(
    "panel-rudolph", False, "CONCEPT 03 · RUDOLPH", "눈밭 위 루돌프 원거리 풀샷",
    "같은 눈밭 구도에 루돌프 후드 점프수트 버전. 위 탭에서 산타·루돌프를 바꿔가며 프롬프트를 복사하세요.",
    shots(("attachments/2026-12-09/IMG_8148-c4fe6e7443324eb2bef05bbf43cec5e7.jpg", "눈밭 라이카 필름 루돌프 원거리 풀샷 예시", "루돌프 버전"),),
    "PROMPT · SNOW RUDOLPH", "prompt-snow-rudolph", "snow-rudolph",
)

build("snow", dict(
    title="너를위한포스터 · 눈밭 라이카 필름 원거리 풀샷 (산타·루돌프) | 크리스마스 AI 사진 프롬프트",
    desc="아이 사진 한 장으로 만드는 눈밭 라이카 필름 원거리 풀샷. 산타 버전과 루돌프 버전 중 골라 제미나이(Gemini)에 사진을 올리고 프롬프트를 복사해 붙여넣기만 하세요. 너를위한포스터.",
    og_title="눈밭 라이카 필름 원거리 풀샷 · 산타/루돌프 크리스마스 AI 프롬프트",
    og_desc="광활한 눈밭 저 멀리 작은 아이 하나와 2단 눈사람. 산타·루돌프 두 버전 프롬프트.",
    og_alt="눈밭 라이카 필름 원거리 풀샷 예시 화보",
    url="https://thisisforyouposter.github.io/snow/",
    tag="CONCEPT 03 · SNOWFIELD",
    h1="눈밭 위,<br><em>산타와 루돌프</em>",
    lede="광활한 눈밭 저 멀리, 작은 아이 하나와 2단 눈사람. 라이카 필름 카메라로 찍은 듯한 조용한 원거리 풀샷입니다. 아래 탭에서 산타 버전과 루돌프 버전을 골라 프롬프트를 복사하세요.",
    kicker="TWO VERSIONS",
    section_title="산타 버전 · 루돌프 버전",
    section_sub="마음에 드는 쪽을 골라 프롬프트를 복사하세요.",
    tabs=snow_tabs,
    body=snow_body,
    prompts=["prompt-snow-santa", "prompt-snow-rudolph"],
))

build("peephole", dict(
    title="너를위한포스터 · 현관문 외시경 피시뷰 산타 | 크리스마스 AI 사진 프롬프트",
    desc="아이 사진 한 장으로 만드는 현관문 외시경 피시뷰 Y2K 플래시 화보. 제미나이(Gemini)에 사진을 올리고 프롬프트를 복사해 붙여넣기만 하세요. 너를위한포스터.",
    og_title="현관문 외시경 피시뷰 · 크리스마스 AI 프롬프트",
    og_desc="황동 외시경 링 정중앙에 비친 아이 얼굴, 눈 내리는 유럽 현관과 Y2K 직광 플래시.",
    og_alt="현관문 외시경 피시뷰 예시 화보",
    url="https://thisisforyouposter.github.io/peephole/",
    tag="CONCEPT 04 · PEEPHOLE",
    h1="현관문 <em>외시경</em><br>피시뷰",
    lede="황동 외시경 렌즈 정중앙, 정면으로 렌즈를 올려다보는 아이. 눈 내리는 유럽 현관이 볼록 거울처럼 휘어지고, Y2K 컴팩트 카메라 직광 플래시가 터집니다.",
    kicker="CONCEPT 04",
    section_title="정면 중앙 황동 외시경 피시뷰",
    section_sub="이 페이지에서는 외시경 컨셉 하나만 담았어요.",
    body=shots(("work/xmas-site/img-src/peephole-clean.jpg", "현관문 외시경 피시뷰 예시", "외시경 피시뷰"),)
    + "\n\n      " + USAGE + "\n\n      " + prompt_card("PROMPT · PEEPHOLE", "prompt-peephole", "peephole")
    + "\n\n      " + SCROLL_CTA,
    prompts=["prompt-peephole"],
))

build("santa3cut", dict(
    title="너를위한포스터 · 산타 3컷 포토스트립 + 왕방울 루돌프코 | 크리스마스 AI 사진 프롬프트",
    desc="아이 사진 한 장으로 만드는 산타 3컷 포토스트립. 왕방울 빨간 루돌프코(수염 없음), 넓은 검정 매트 프레임. 제미나이(Gemini)에 사진을 올리고 프롬프트를 복사해 붙여넣기만 하세요. 너를위한포스터.",
    og_title="산타 3컷 포토스트립 · 왕방울 루돌프코 크리스마스 AI 프롬프트",
    og_desc="빨간 벨벳 산타모자 + 왕방울 빨간 코, 수염 없는 3컷 포토스트립. 넓은 검정 프레임 버전.",
    og_alt="산타 3컷 포토스트립 예시 화보",
    url="https://thisisforyouposter.github.io/santa3cut/",
    tag="CONCEPT 05 · 3-CUT STRIP",
    h1="산타 <em>3컷</em><br>포토스트립",
    lede="빨간 벨벳 산타모자에 왕방울 루돌프코, 수염은 없이. 웃음·윙크·볼빵빵 세 컷을 한 장에 담아 넓은 검정 매트 프레임에 넣습니다.",
    kicker="CONCEPT 05",
    section_title="산타 3컷 + 왕방울 루돌프코 (수염 없음)",
    section_sub="이 페이지에서는 3컷 포토스트립 컨셉 하나만 담았어요.",
    body=shots(("work/xmas-site/img-src/santa3cut-strip.jpg", "산타 3컷 포토스트립 예시", "산타 3컷 포토스트립"),)
    + "\n\n      " + USAGE + "\n\n      " + prompt_card("PROMPT · 3-CUT SANTA", "prompt-santa3cut", "santa3cut")
    + "\n\n      " + SCROLL_CTA,
    prompts=["prompt-santa3cut"],
))

build("snowheart", dict(
    title="너를위한포스터 · 눈 하트 파란 하늘 스냅 | 크리스마스 AI 사진 프롬프트",
    desc="아이 사진 한 장으로 만드는 눈 하트 파란 하늘 스냅. 두꺼운 눈벽을 하트 모양으로 뚫고 그 위에서 아래 카메라를 내려다보는 아이. 제미나이(Gemini)에 사진을 올리고 프롬프트를 복사해 붙여넣기만 하세요. 너를위한포스터.",
    og_title="눈 하트 파란 하늘 스냅 · 크리스마스 AI 프롬프트",
    og_desc="하트 모양 눈구멍 정중앙, 아래 카메라를 내려다보는 아이와 맑은 파란 겨울 하늘. 사진 한 장 + 프롬프트 한 번이면 끝.",
    og_alt="눈 하트 파란 하늘 스냅 예시 화보",
    url="https://thisisforyouposter.github.io/snowheart/",
    tag="CONCEPT 06 · SNOW HEART",
    h1="눈 하트<br><em>파란 하늘</em> 스냅",
    lede="두꺼운 눈벽을 하트 모양으로 뚫고, 그 위에서 아래쪽 카메라를 내려다보며 활짝 웃는 아이. 뒤로는 맑고 진한 파란 겨울 하늘이 가득합니다.",
    kicker="CONCEPT 06",
    section_title="정중앙 하트 눈구멍 · 파란 겨울 하늘",
    section_sub="이 페이지에서는 눈 하트 컨셉 하나만 담았어요.",
    body=shots(
        ("work/xmas-site/img-src/snowheart-daughter.jpg", "눈 하트 파란 하늘 스냅 예시 (딸)", "딸 버전"),
        ("work/xmas-site/img-src/snowheart-son.jpg", "눈 하트 파란 하늘 스냅 예시 (아들)", "아들 버전"),
    )
    + "\n\n      " + USAGE + "\n\n      " + prompt_card("PROMPT · SNOW HEART", "prompt-snowheart", "snowheart")
    + "\n\n      " + SCROLL_CTA,
    prompts=["prompt-snowheart"],
))
