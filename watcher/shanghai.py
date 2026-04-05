import requests
from lxml import etree
import time

class Scrap():
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36 Edg/130.0.0.0",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate",
            "Connection": "keep-alive",
            "Referer": "http://wsbs.wgj.sh.gov.cn/",
            "Upgrade-Insecure-Requests": "1",
            "Cache-Control": "max-age=0"
        }

    # 你要求的函数名 nextpage
    def nextpage(self, page):
        url = "http://wsbs.wgj.sh.gov.cn/shwgj_ywtb/core/web/welcome/index!toResultNotice.action?flag=1"
        data = {
            "pageDoc.pageNo": page
        }
        return url, data

    # 核心：唯一ID做KEY，一条都不丢，精准数量
    def crawl_articles(self, max_count: int = 50) -> dict:
        result = {}  # 保持字典
        page = 1

        while True:
            # 够数停止
            if len(result) >= max_count:
                break

            url, form_data = self.nextpage(page)
            try:
                print(f"正在爬取第 {page} 页 | 已获取 {len(result)}/{max_count} 条")
                resp = requests.post(url, headers=self.headers, data=form_data, timeout=15)
                resp.encoding = "utf-8"
                html = etree.HTML(resp.text)

                # 定位所有a标签
                a_list = html.xpath('//div[@id="xkjg"]//table//tr/td[1]/a')
                if not a_list:
                    print("✅ 已无更多数据")
                    break

                for a in a_list:
                    # 达到上限就停
                    if len(result) >= max_count:
                        break

                    # 标题
                    title = a.xpath('string(.)').strip()
                    # 原始链接
                    href = a.xpath('@href')[0]
                    # 完整链接
                    full_href = "http://wsbs.wgj.sh.gov.cn" + href

                    # -----------------------
                    # 关键：从链接里提取唯一 ID 作为字典 KEY ✅
                    # 示例：...?id=000000009d42893d019d51389e393135
                    # -----------------------
                    _id = href.split("id=")[-1]

                    # 用唯一ID做key，永远不重复、不丢失
                    result[_id] = {
                        "title": title,
                        "href": full_href
                    }

                page += 1
                time.sleep(0.3)

            except Exception as e:
                print(f"第{page}页异常：{e}")
                break

        return result
