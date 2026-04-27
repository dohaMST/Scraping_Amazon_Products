# import scrapy


# class AmazonSpiderSpider(scrapy.Spider):
#     name = "amazon_spider"
#     allowed_domains = ["www.amazon.in"]
#     start_urls = ["https://www.amazon.in/"]

#     def start_requests(self):
#         keyword = ['pendrive']
#         for word in keyword:
#             url = f'https://www.amazon.in/s?k={word}'
#             yield scrapy.Request(url=url)
#         # return super().start_requests()
    
#     def parse(self, response):
#         products_url = response.css('div.puisg-col-inner a::attr(href)').getall()
#         for prt in products_url:
#             product_url = "https://www.amazon.in" + prt
#             yield response.follow(product_url, callback=self.parse_product)

#     def parse_product(self, response):
#         price = response.css('span.a-price-whole::text').get()
#         print('\n\n\n\n\n\n\n\n')
#         print(price)

import scrapy
from scrapy_playwright.page import PageMethod

class AmazonSpiderSpider(scrapy.Spider):
    name = "amazon_spider"
    allowed_domains = ["www.amazon.in"]

    def start_requests(self):
        keywords = ['pendrive']
        for word in keywords:
            url = f'https://www.amazon.in/s?k={word}'
            # Step 1: Tell Scrapy to open this search page in a Playwright browser
            yield scrapy.Request(
                url=url,
                meta={
                    "playwright": True,
                    "playwright_include_page": True,
                    "playwright_page_methods": [
                        # Step 2: Scroll down to make sure all products load
                        PageMethod("evaluate", "window.scrollBy(0, document.body.scrollHeight)"),
                        # Wait for the product grid to actually appear
                        PageMethod("wait_for_selector", "div.puisg-col-inner"),
                    ],
                }
            )

    def parse(self, response):
        # Filter links to avoid the 'void(0)' error we had before
        products_url = response.css('div.puisg-col-inner a::attr(href)').getall()
        
        for prt in products_url:
            # Only follow links that look like actual product paths
            if '/dp/' in prt or '/gp/' in prt:
                product_url = "https://www.amazon.in" + prt
                
                # Step 3: Use Playwright for the product page too
                # This helps bypass the "Bot Check" on individual pages
                yield response.follow(
                    product_url, 
                    callback=self.parse_product,
                    meta={"playwright": True}
                )

    def parse_product(self, response):
        # Playwright has rendered the JS, so the price selector is much more reliable
        price = response.css('span.a-price-whole::text').get()
        title = response.css('span#productTitle::text').get()
        
        if price:
            yield {
                'title': title.strip() if title else "No Title",
                'price': price.replace(',', ''),
            }
        print('\n\n\n\n\n\n\n\n')
        print(price)