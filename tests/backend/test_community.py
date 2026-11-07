

def test_profanity_filter_matches_whole_words_only():
    from app.services.community_moderation import contains_profanity
    assert contains_profanity('this is crap') and contains_profanity('Damn!')
    assert not contains_profanity('Vasai Scrap Dealer') and not contains_profanity('scrapyard')
