import feedparser
import logging

logger = logging.getLogger(__name__)

class RSSAggregationService:
    """
    Custom ingestion system for crypto news, blogs, and governance forums.
    Aggregates disparate RSS feeds into a unified signal stream.
    """
    
    DEFAULT_FEEDS = [
        "https://blog.ethereum.org/feed.xml",
        "https://messari.io/rss",
        "https://cointelegraph.com/rss"
    ]

    @staticmethod
    def fetch_feed_entries(url, limit=5):
        """Fetches and parses entries from a single RSS feed."""
        try:
            feed = feedparser.parse(url)
            entries = feed.entries[:limit]
            return [
                {
                    "title": entry.title,
                    "link": entry.link,
                    "published": getattr(entry, 'published', 'Unknown Date'),
                    "summary": getattr(entry, 'summary', ''),
                    "source_url": url
                }
                for entry in entries
            ]
        except Exception as e:
            logger.error(f"RSS Fetch Failed ({url}): {str(e)}")
            return []

    @staticmethod
    def aggregate_governance_signals(custom_feeds=None):
        """
        Aggregates signals from multiple governance and protocol blogs.
        """
        feeds = custom_feeds or RSSAggregationService.DEFAULT_FEEDS
        all_signals = []
        
        for feed_url in feeds:
            entries = RSSAggregationService.fetch_feed_entries(feed_url)
            all_signals.extend(entries)
            
        return all_signals
