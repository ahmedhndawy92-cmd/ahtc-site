# Articles written by editors through /admin (Decap CMS), stored as Markdown in content/articles/.
import os, re, glob, html
import yaml, markdown

TAGS = ["شروحات", "حكايات", "قرارات وقوانين", "فاتورة إلكترونية", "ضرائب عقارية", "نصايح لأصحاب الشغل"]
SERVICE_BY_TAG = {"فاتورة إلكترونية": "e-invoice", "ضرائب عقارية": "tax-file", "قرارات وقوانين": "tax-disputes"}
OWNER = "د. أحمد هنداوي"

def _slug(path):
    return os.path.splitext(os.path.basename(path))[0]

def load():
    out = []
    for fp in sorted(glob.glob("content/articles/*.md")):
        raw = open(fp, encoding="utf-8").read()
        m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", raw, re.S)
        if not m:
            continue
        fm = yaml.safe_load(m.group(1)) or {}
        if fm.get("draft"):
            continue
        body_md = m.group(2)
        body = markdown.markdown(body_md, extensions=["extra", "sane_lists"], output_format="html")
        # editors can't inject scripts or inline handlers
        body = re.sub(r"<\s*(script|iframe|style|object|embed)[^>]*>.*?<\s*/\s*\1\s*>", "", body, flags=re.S | re.I)
        body = re.sub(r"\son\w+\s*=\s*(\"[^\"]*\"|'[^']*'|[^\s>]+)", "", body, flags=re.I)
        body = re.sub(r"(href|src)\s*=\s*([\"'])\s*javascript:[^\"']*\2", r'\1="#"', body, flags=re.I)
        title = str(fm.get("title", "")).strip()
        if not title:
            continue
        date = str(fm.get("date", ""))[:10]
        tag = fm.get("tag") or "شروحات"
        cover = fm.get("cover") or ""
        og = cover.split("/img/", 1)[1] if cover.startswith("/img/") else "og.png"
        author = str(fm.get("author") or OWNER).strip()
        summary = str(fm.get("summary") or "").strip()
        first = re.sub(r"<[^>]+>", "", body).strip().split("\n")[0][:155]
        out.append(dict(
            slug=_slug(fp), title=title, h1=title, meta=summary or first, kw=str(fm.get("keywords") or ""),
            date=date, service=SERVICE_BY_TAG.get(tag, "tax-file"), aside=title[:60], og=og, tag=tag,
            close=("عندك سؤال في الموضوع ده؟", "ابعت لنا على واتساب، ونرد عليك بالخطوة الجاية."),
            author=author, author_title=str(fm.get("author_title") or "").strip(),
            body_html=(f'<figure class="cover"><img src="{html.escape(cover)}" alt="" loading="lazy"></figure>' if cover else "") + body,
            faq=[], cms=True))
    return out

ADMIN_HTML = """<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>لوحة تحكم AHTC</title>
<link rel="icon" href="/img/icon32.png">
<style>body{font-family:"IBM Plex Sans Arabic",system-ui,sans-serif}</style>
</head><body>
<script src="/admin/decap-cms.js"></script>
</body></html>"""

ADMIN_CONFIG = """backend:
  name: github
  repo: {repo}
  branch: main
  base_url: https://ahtc-eg.com
  auth_endpoint: .netlify/functions/auth
  open_authoring: true
  commit_messages:
    create: 'مقال جديد: {{{{slug}}}}'
    update: 'تعديل: {{{{slug}}}}'
    delete: 'حذف: {{{{slug}}}}'
    uploadMedia: 'صورة: {{{{path}}}}'
    deleteMedia: 'حذف صورة: {{{{path}}}}'
    openAuthoring: '{{{{message}}}}'
publish_mode: editorial_workflow
locale: ar
site_url: https://ahtc-eg.com
display_url: https://ahtc-eg.com
logo_url: https://ahtc-eg.com/img/logo.png
media_folder: content/uploads
public_folder: /img/uploads
slug:
  encoding: unicode
  clean_accents: false
collections:
  - name: articles
    label: المقالات
    label_singular: مقال
    description: اكتب مقال جديد واحفظه. المقال مش هيتنشر غير بعد موافقة د. أحمد.
    folder: content/articles
    create: true
    slug: '{{{{year}}}}-{{{{month}}}}-{{{{day}}}}-{{{{slug}}}}'
    preview_path: articles/{{{{slug}}}}
    summary: '{{{{title}}}} · {{{{author}}}}'
    sortable_fields: [date, title, author]
    fields:
      - {{label: العنوان, name: title, widget: string, hint: عنوان واضح يقول المقال بيتكلم عن إيه}}
      - {{label: ملخص قصير, name: summary, widget: text, required: false, hint: سطرين بيظهروا في جوجل وفي الشير على فيسبوك}}
      - {{label: القسم, name: tag, widget: select, options: {tags}, default: شروحات}}
      - {{label: اسم الكاتب, name: author, widget: string}}
      - {{label: صفة الكاتب, name: author_title, widget: string, required: false, hint: مثلًا محاسب، أو محامي ضرائب}}
      - {{label: التاريخ, name: date, widget: datetime, format: YYYY-MM-DD, date_format: YYYY-MM-DD, time_format: false}}
      - {{label: صورة الغلاف, name: cover, widget: image, required: false, hint: الأحسن تكون عرضية، 1200 في 630}}
      - {{label: كلمات البحث, name: keywords, widget: string, required: false, hint: كلمات مفصولة بفاصلة}}
      - {{label: نص المقال, name: body, widget: markdown, buttons: [bold, italic, link, heading-two, heading-three, quote, bulleted-list, numbered-list]}}
"""

def admin_config(repo):
    return ADMIN_CONFIG.format(repo=repo, tags="[" + ", ".join(TAGS) + "]")
