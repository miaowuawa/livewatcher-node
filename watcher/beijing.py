import requests
from lxml import etree
import time
class Scrap:
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9",
            "Accept-Encoding": "gzip, deflate",
            "Connection": "keep-alive",
            "Referer": "https://banshi.whlyj.beijing.gov.cn/",
            "Upgrade-Insecure-Requests": "1"
        }

    # 统一翻页函数名
    def nextpage(self, page):
        return f"https://banshi.whlyj.beijing.gov.cn/cms/web/whj/index.jsp?name=&curPage={page}"

    def crawl_articles(self, max_count: int = 50) -> dict:
        result = {}
        page = 1
        base_url = "https://banshi.whlyj.beijing.gov.cn/cms/web/whj/"

        while True:
            if len(result) >= max_count:
                break

            url = self.nextpage(page)
            try:
                print(f"北京 第 {page} 页 | 已获取 {len(result)}/{max_count} 条")
                resp = requests.get(url, headers=self.headers, timeout=15)
                resp.encoding = "utf-8"
                html = etree.HTML(resp.text)

                a_list = html.xpath('//div[@class="articleList2"]//li/a')
                if not a_list:
                    print("✅ 无更多数据")
                    break

                for a in a_list:
                    if len(result) >= max_count:
                        break

                    href_parts = a.xpath("@href")
                    title_text = a.xpath("string(.)").strip()

                    if not href_parts or not title_text:
                        continue

                    href = href_parts[0]

                    # 提取 id 作为唯一 key
                    try:
                        _id = href.split("id=")[-1].strip()
                    except:
                        continue

                    full_href = base_url + href

                    result[_id] = {
                        "title": title_text,
                        "href": full_href
                    }

                page += 1
                time.sleep(0.3)

            except Exception as e:
                print(f"第{page}页异常：{str(e)}")
                break

        return result