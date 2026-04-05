import requests
import json
import time
from lxml import etree

# 广州文旅厅 爬虫（修复索引越界 + ID 作为 KEY）
class Scrap():
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36 Edg/130.0.0.0",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Referer": "https://whly.gd.gov.cn/",
            "Upgrade-Insecure-Requests": "1",
            "Cache-Control": "max-age=0"
        }

    # 翻页函数
    def nextpage(self, page) -> str:
        if page == 1:
            return "https://whly.gd.gov.cn/open_newzwwgk/index.html"
        else:
            return f"https://whly.gd.gov.cn/open_newzwwgk/index_{page}.html"

    # 核心：安全提取 + ID 做 KEY + 无报错
    def crawl_articles(self, max_count: int = 50) -> dict:
        result = {}
        page = 1

        while True:
            if len(result) >= max_count:
                break

            url = self.nextpage(page)
            try:
                print(f"正在爬取第 {page} 页 | 已获取 {len(result)}/{max_count} 条")
                resp = requests.get(url, headers=self.headers, timeout=12)
                resp.encoding = "utf-8"
                html = etree.HTML(resp.text)

                a_list = html.xpath("//div[@class='listm_r']//a")
                if not a_list:
                    print("✅ 已无更多数据")
                    break

                for a in a_list:
                    if len(result) >= max_count:
                        break

                    # ====================
                    # ✅ 安全获取，防止越界
                    # ====================
                    title = a.xpath('@title')
                    href = a.xpath('@href')

                    # 跳过不完整数据
                    if not title or not href:
                        continue

                    title = title[0].strip()
                    href = href[0].strip()

                    # 提取 ID
                    try:
                        _id = href.split("post_")[-1].replace(".html", "")
                    except:
                        continue

                    # 存入结果
                    result[_id] = {
                        "title": title,
                        "href": href
                    }

                page += 1
                time.sleep(0.3)

            except Exception as e:
                print(f"第{page}页异常：{str(e)}")
                break

        return result
