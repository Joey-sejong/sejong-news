import requests
from bs4 import BeautifulSoup
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import os

SEND_FROM    = os.environ["GMAIL_USER"]
APP_PASSWORD = os.environ["GMAIL_PASS"]
SEND_TO      = os.environ["SEND_TO"]
KEYWORDS     = ["세종대학교", "세종대"]

def fetch_news():
    articles = []
    for keyword in KEYWORDS:
        url = f"https://news.google.com/rss/search?q={requests.utils.quote(keyword)}&hl=ko&gl=KR&ceid=KR:ko"
        res = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(res.content, "xml")
        for item in soup.find_all("item")[:10]:
            title = item.title.text
            link  = item.link.text
            pub   = item.pubDate.text if item.pubDate else ""
            if not any(a["title"] == title for a in articles):
                articles.append({"title": title, "link": link, "date": pub})
    return articles[:20]

def send_email(articles):
    if not articles:
        print("수집된 기사 없음")
        return

    rows = "".join(
        f'<tr><td style="padding:8px;border-bottom:1px solid #eee;">'
        f'<a href="{a["link"]}" style="color:#1a73e8;">{a["title"]}</a>'
        f'<br><small style="color:#888;">{a["date"]}</small></td></tr>'
        for a in articles
    )
    html = f"""
    <html><body>
    <h2>📰 세종대학교 뉴스 ({len(articles)}건)</h2>
    <table style="width:100%;font-family:sans-serif;font-size:14px;">
    {rows}
    </table>
    </body></html>
    """

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"[세종대 뉴스] 오늘의 주요 기사 {len(articles)}건"
    msg["From"]    = SEND_FROM
    msg["To"]      = SEND_TO
    msg.attach(MIMEText(html, "html"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(SEND_FROM, APP_PASSWORD)
        server.sendmail(SEND_FROM, SEND_TO, msg.as_string())
    print("이메일 발송 완료!")

if __name__ == "__main__":
    articles = fetch_news()
    send_email(articles)
