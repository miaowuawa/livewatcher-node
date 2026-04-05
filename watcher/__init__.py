from typing import Protocol

class Scraper(Protocol):
    def nextpage(self,page) -> str:
        ...
    def crawl_articles(self, max_count: int = 50) -> dict:
        ...
