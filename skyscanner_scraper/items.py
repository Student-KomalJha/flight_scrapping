# Define here the models for your scraped items

# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

# import scrapy


# class SkyscannerScraperItem(scrapy.Item):
#     # define the fields for your item here like:
#     # name = scrapy.Field()
#     pass





#**********************************************************************************************************************
import scrapy

class FlightItem(scrapy.Item):
    airline = scrapy.Field()
    departure_time = scrapy.Field()
    arrival_time = scrapy.Field()
    price = scrapy.Field()
    currency = scrapy.Field()
    origin = scrapy.Field()
    destination = scrapy.Field()
    departure_date = scrapy.Field()
    return_date = scrapy.Field()
    scraped_at = scrapy.Field()
    url = scrapy.Field()