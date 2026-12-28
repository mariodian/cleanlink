#!/usr/bin/env python3
"""End-to-end URL cleaning tests using macOS `shortcuts run`."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from helpers import ROOT, compile_shortcut, ensure_shortcut_installed, run_shortcut_json

RULES_FILE = ROOT / "rules.txt"
TEST_HARNESS_SRC = ROOT / "tests" / "test-harness.cherri"
TEST_HARNESS_SHORTCUT = ROOT / "tests" / "Copy & Clean URL Test.shortcut"
SHORTCUT_NAME = "Copy & Clean URL Test"

TEST_CASES = [
    (
        "x.com removes s param",
        "https://x.com/user/status/123456?s=20",
        "https://x.com/user/status/123456",
    ),
    (
        "www.x.com strips www prefix when matching",
        "https://www.x.com/user/status/123456?s=20",
        "https://www.x.com/user/status/123456",
    ),
    (
        "m.x.com strips m prefix when matching",
        "https://m.x.com/user/status/123456?s=20",
        "https://m.x.com/user/status/123456",
    ),
    (
        "x.com removes a, s, t params",
        "https://x.com/user/status/123456?a=abc123&s=20&t=oldtok",
        "https://x.com/user/status/123456",
    ),
    (
        "x.com preserves other params",
        "https://x.com/user/status/123456?a=abc123&s=20&lang=en",
        "https://x.com/user/status/123456?lang=en",
    ),
    (
        "twitter.com removes ref_src and ref_url",
        "https://twitter.com/user/status/123456?ref_src=twsrc&ref_url=https%3A%2F%2Fexample.com&s=20",
        "https://twitter.com/user/status/123456",
    ),
    (
        "youtu.be removes si param",
        "https://youtu.be/dQw4w9WgXcQ?si=abc123XYZ",
        "https://youtu.be/dQw4w9WgXcQ",
    ),
    (
        "youtu.be preserves timestamp param",
        "https://youtu.be/dQw4w9WgXcQ?si=abc123XYZ&t=42",
        "https://youtu.be/dQw4w9WgXcQ?t=42",
    ),
    (
        "youtu.be preserves URL fragment",
        "https://youtu.be/dQw4w9WgXcQ?si=abc123XYZ#chapter-2",
        "https://youtu.be/dQw4w9WgXcQ#chapter-2",
    ),
    (
        "youtube.com removes tracking params and keeps v and t",
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ&si=abc123&pp=ygU&embeds_referring_euri=https%3A%2F%2Fexample.com&embeds_referring_origin=https%3A%2F%2Fexample.com&t=42",
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=42",
    ),
    (
        "music.youtube.com removes si and feature",
        "https://music.youtube.com/watch?v=dQw4w9WgXcQ&si=abc123&feature=shared",
        "https://music.youtube.com/watch?v=dQw4w9WgXcQ",
    ),
    (
        "instagram.com removes 4-letter tracking param",
        "https://www.instagram.com/p/ABC123/?igsh=MzRlODBiNWFlZA==",
        "https://www.instagram.com/p/ABC123/",
    ),
    (
        "instagram.com removes igshid and preserves img_index",
        "https://www.instagram.com/p/ABC123/?igshid=MzRlODBiNWFlZA==&img_index=2",
        "https://www.instagram.com/p/ABC123/?img_index=2",
    ),
    (
        "threads.net removes xmt and slof",
        "https://www.threads.net/@user/post/C1a2B3?xmt=AQGzKx1&slof=1",
        "https://www.threads.net/@user/post/C1a2B3",
    ),
    (
        "threads.com removes xmt and slof",
        "https://www.threads.com/@user/post/C1a2B3?xmt=AQGzKx1&slof=1",
        "https://www.threads.com/@user/post/C1a2B3",
    ),
    (
        "facebook.com removes share trackers and keeps story_fbid",
        "https://www.facebook.com/permalink.php?story_fbid=123&mibextid=abc&rdid=xyz&__cft__[0]=tok&__tn__=R",
        "https://www.facebook.com/permalink.php?story_fbid=123",
    ),
    (
        "tiktok.com removes share tracking params",
        "https://www.tiktok.com/@user/video/123456?_r=1&_t=ZS-98gq&is_from_webapp=1&sender_device=pc&share_app_name=musically&share_iid=999",
        "https://www.tiktok.com/@user/video/123456",
    ),
    (
        "reddit.com removes utm and share_id and keeps context",
        "https://www.reddit.com/r/mac/comments/abc/title/?utm_source=share&utm_medium=ios_app&share_id=xyz&context=3",
        "https://www.reddit.com/r/mac/comments/abc/title/?context=3",
    ),
    (
        "linkedin.com removes utm, trk, and rcm",
        "https://www.linkedin.com/posts/user_activity-123?utm_source=share&utm_medium=member_ios&rcm=ACoAA&trk=public_post",
        "https://www.linkedin.com/posts/user_activity-123",
    ),
    (
        "pinterest.com removes epik and invite_code",
        "https://www.pinterest.com/pin/123456/?epik=dj0yJnU&invite_code=abc",
        "https://www.pinterest.com/pin/123456/",
    ),
    (
        "open.spotify.com removes si and dlsi",
        "https://open.spotify.com/track/4cOdK2wGLETKBW3PvgPWqT?si=abc123&dlsi=xyz",
        "https://open.spotify.com/track/4cOdK2wGLETKBW3PvgPWqT",
    ),
    (
        "soundcloud.com removes si and utm params",
        "https://soundcloud.com/artist/track?si=abc123&utm_source=clipboard&utm_medium=text",
        "https://soundcloud.com/artist/track",
    ),
    (
        "substack.com removes r and utm params",
        "https://substack.com/home/post/p-123?r=abc12&utm_source=share&triedRedirect=true",
        "https://substack.com/home/post/p-123",
    ),
    (
        "medium.com removes source and gi and keeps sk",
        "https://medium.com/@author/post-123?source=friends_link&gi=abc&sk=secretkey",
        "https://medium.com/@author/post-123?sk=secretkey",
    ),
    (
        "amazon.com removes affiliate and recommendation trackers",
        "https://www.amazon.com/dp/B08N5WRWNW?ref_=cm_sw_r&tag=foo-20&pd_rd_r=1&pd_rd_w=2&pd_rd_wg=3&psc=1&sbo=RZvfv%2F%2FHxDF%2BO5021pAnSA%3D%3D",
        "https://www.amazon.com/dp/B08N5WRWNW",
    ),
    (
        "unmatched domain is left untouched",
        "https://example.com/page?s=20&si=123",
        "https://example.com/page?s=20&si=123",
    ),
    (
        "unmatched domain removes all utm_* params",
        "https://example.com/article?utm_source=newsletter&utm_medium=email&utm_campaign=launch&utm_custom=foo",
        "https://example.com/article",
    ),
    (
        "unmatched domain removes utm_* params and preserves other params and fragment",
        "https://example.com/article?utm_source=newsletter&id=42&utm_medium=email&utm_content=cta#comments",
        "https://example.com/article?id=42#comments",
    ),
    (
        "unmatched domain removes uppercase UTM_* params and preserves non-utm prefix params",
        "https://example.com/article?UTM_SOURCE=Newsletter&not_utm_source=1&utm_term=test",
        "https://example.com/article?not_utm_source=1",
    ),
    (
        "unmatched domain removes global click and newsletter trackers",
        "https://example.com/post?fbclid=IwAR123&gclid=Cj0KCQ&msclkid=abc&mc_cid=111&mc_eid=222&_hsenc=p2&_hsmi=99&srsltid=AfmBOo&id=7#top",
        "https://example.com/post?id=7#top",
    ),
    (
        "unmatched domain removes Matomo and HubSpot ad params",
        "https://example.com/page?mtm_campaign=spring&mtm_source=blog&hsa_acc=1&hsa_cam=2&pk_campaign=launch&q=search",
        "https://example.com/page?q=search",
    ),
    (
        "nytimes.com removes share trackers and preserves gift token",
        "https://www.nytimes.com/2026/01/01/world/story.html?smid=url-share&smtyp=cur&unlocked_article_code=1.ABC",
        "https://www.nytimes.com/2026/01/01/world/story.html?unlocked_article_code=1.ABC",
    ),
    (
        "bbc.com removes adjacent at_* and ns_* params",
        "https://www.bbc.com/news/articles/c123?at_medium=social&at_campaign=news&ns_mchannel=social&ocid=1&xtor=AL-72",
        "https://www.bbc.com/news/articles/c123",
    ),
    (
        "bbc.co.uk removes at_* params",
        "https://www.bbc.co.uk/news/uk-123?at_bbc_team=editorial&at_link_id=abc",
        "https://www.bbc.co.uk/news/uk-123",
    ),
    (
        "theguardian.com removes CMP param",
        "https://www.theguardian.com/world/2026/jan/01/story?CMP=share_btn_url",
        "https://www.theguardian.com/world/2026/jan/01/story",
    ),
    (
        "washingtonpost.com removes itid and preserves gift token",
        "https://www.washingtonpost.com/politics/2026/01/01/story/?itid=hp-top-table-main&pwapi_token=eyJ0eXAi",
        "https://www.washingtonpost.com/politics/2026/01/01/story/?pwapi_token=eyJ0eXAi",
    ),
    (
        "wsj.com removes mod and reflink and preserves gift token",
        "https://www.wsj.com/articles/story-123?mod=hp_lead_pos1&reflink=desktopwebshare_permalink&st=abc123",
        "https://www.wsj.com/articles/story-123?st=abc123",
    ),
    (
        "ft.com removes shareType, emailId, segmentId, and ftcamp",
        "https://www.ft.com/content/7d3612fb-1234-5678-90ab-cdef12345678?shareType=nongift&emailId=abc&segmentId=def&ftcamp=engage",
        "https://www.ft.com/content/7d3612fb-1234-5678-90ab-cdef12345678",
    ),
    (
        "bloomberg.com removes sref and srnd",
        "https://www.bloomberg.com/news/articles/2026-01-01/story?sref=abc123&srnd=homepage-americas&leadSource=uverify%20wall",
        "https://www.bloomberg.com/news/articles/2026-01-01/story",
    ),
    (
        "reuters.com removes taid",
        "https://www.reuters.com/world/story-2026-01-01/?taid=65a1b2c3",
        "https://www.reuters.com/world/story-2026-01-01/",
    ),
    (
        "cnn.com removes source",
        "https://www.cnn.com/2026/01/01/world/story/index.html?source=newsletter",
        "https://www.cnn.com/2026/01/01/world/story/index.html",
    ),
    (
        "forbes.com removes sh",
        "https://www.forbes.com/sites/author/2026/01/01/story/?sh=1a2b3c4d",
        "https://www.forbes.com/sites/author/2026/01/01/story/",
    ),
    (
        "goodreads.com removes search tracking params",
        "https://www.goodreads.com/book/show/12345?from_search=true&from_srp=true&qid=abc&rank=1&ref=nav_sb_ss_1_5",
        "https://www.goodreads.com/book/show/12345",
    ),
    (
        "apps.apple.com removes pt, ct, mt, and ign-its* and preserves l",
        "https://apps.apple.com/us/app/example/id123456789?pt=12346&ct=SummerCampaign&mt=8&ign-itscg=30200&ign-itsct=apps_box_badge&l=en-GB",
        "https://apps.apple.com/us/app/example/id123456789?l=en-GB",
    ),
    (
        "music.apple.com removes itscg and itsct and preserves track i",
        "https://music.apple.com/us/album/example/12345?i=67890&itscg=30200&itsct=music_box_link&ls=1&app=music",
        "https://music.apple.com/us/album/example/12345?i=67890",
    ),
    (
        "podcasts.apple.com removes itscg and itsct and preserves episode i",
        "https://podcasts.apple.com/us/podcast/show/id12345?i=100067890&itscg=30200&itsct=podcast_box",
        "https://podcasts.apple.com/us/podcast/show/id12345?i=100067890",
    ),
    (
        "tv.apple.com removes itscg and itsct",
        "https://tv.apple.com/us/show/example/umc.cmc.123?itscg=30200&itsct=tv_box",
        "https://tv.apple.com/us/show/example/umc.cmc.123",
    ),
    (
        "imdb.com removes ref_ and pf_rd_* params",
        "https://www.imdb.com/title/tt0111161/?ref_=nv_sr_srsg_0&pf_rd_m=A2F&pf_rd_r=XYZ",
        "https://www.imdb.com/title/tt0111161/",
    ),
    (
        "twitch.tv removes tt_medium and tt_content",
        "https://www.twitch.tv/channel?tt_medium=share&tt_content=live",
        "https://www.twitch.tv/channel",
    ),
    (
        "store.steampowered.com removes snr",
        "https://store.steampowered.com/app/620/Portal_2/?snr=1_7_7_151_150_1",
        "https://store.steampowered.com/app/620/Portal_2/",
    ),
    (
        "amazon.co.uk removes affiliate and recommendation trackers",
        "https://www.amazon.co.uk/dp/B08N5WRWNW?ref_=cm_sw_r&tag=foo-21&pd_rd_r=1&psc=1",
        "https://www.amazon.co.uk/dp/B08N5WRWNW",
    ),
    (
        "ebay.com removes tracking params and preserves var",
        "https://www.ebay.com/itm/123456789?_trkparms=abc&_trksid=p234&mkcid=16&mkrid=711&campid=533&itmmeta=xyz&var=42",
        "https://www.ebay.com/itm/123456789?var=42",
    ),
    (
        "etsy.com removes click tracking params",
        "https://www.etsy.com/listing/123456/item?ref=share_v4_lx&click_key=abc&click_sum=def&organic_search_click=1",
        "https://www.etsy.com/listing/123456/item",
    ),
    (
        "aliexpress.com removes tracking params",
        "https://www.aliexpress.com/item/100500123.html?spm=a2g0o&pdp_npi=4%40dis&algo_pvid=abc&curPageLogUid=xyz&scm-url=1",
        "https://www.aliexpress.com/item/100500123.html",
    ),
    (
        "walmart.com removes ath* and from params",
        "https://www.walmart.com/ip/item/12345?athbdg=L1600&athcpid=abc&from=/search",
        "https://www.walmart.com/ip/item/12345",
    ),
    (
        "airbnb.com removes search tracking params and preserves booking params",
        "https://www.airbnb.com/rooms/12345?check_in=2026-07-01&adults=2&source_impression_id=p3_123&federated_search_id=abc&search_type=filter_change",
        "https://www.airbnb.com/rooms/12345?check_in=2026-07-01&adults=2",
    ),
    (
        "amazon.com.au matches last multi-part TLD in bracketed rule",
        "https://www.amazon.com.au/dp/B08N5WRWNW?ref_=cm_sw_r&tag=foo-22&psc=1",
        "https://www.amazon.com.au/dp/B08N5WRWNW",
    ),
    (
        "ebay.de matches last TLD in bracketed rule",
        "https://www.ebay.de/itm/123456789?_trkparms=abc&_trksid=p234&var=42",
        "https://www.ebay.de/itm/123456789?var=42",
    ),
    (
        "amazon.co does not partially match co.uk or com",
        "https://www.amazon.co/dp/B08N5WRWNW?tag=foo-20",
        "https://www.amazon.co/dp/B08N5WRWNW?tag=foo-20",
    ),
    (
        "amazon.com.br does not match com in bracketed rule",
        "https://www.amazon.com.br/dp/B08N5WRWNW?tag=foo-20",
        "https://www.amazon.com.br/dp/B08N5WRWNW?tag=foo-20",
    ),
    (
        "amazon.coxuk does not match co.uk via unescaped dot",
        "https://www.amazon.coxuk/dp/B08N5WRWNW?tag=foo-20",
        "https://www.amazon.coxuk/dp/B08N5WRWNW?tag=foo-20",
    ),
    (
        "uppercase AMAZON.CO.UK matches bracketed rule case-insensitively",
        "https://WWW.AMAZON.CO.UK/dp/B08N5WRWNW?tag=foo-21&psc=1",
        "https://WWW.AMAZON.CO.UK/dp/B08N5WRWNW",
    ),
    (
        "single-label hostname still applies global rule without error",
        "http://localhost/page?utm_source=test&id=1",
        "http://localhost/page?id=1",
    ),
    (
        "podcasts.apple.com combines shared and per-subdomain params",
        "https://podcasts.apple.com/us/podcast/show/id12345?i=100067890&itscg=30200&at=1000l&ct=share&uo=4",
        "https://podcasts.apple.com/us/podcast/show/id12345?i=100067890",
    ),
    (
        "support.apple.com does not match bracketed apple.com subdomains",
        "https://support.apple.com/en-us/12345?itscg=30200&itsct=support",
        "https://support.apple.com/en-us/12345?itscg=30200&itsct=support",
    ),
    (
        "apple.com apex does not match bracketed apple.com subdomains",
        "https://apple.com/shop?itscg=30200&itsct=store",
        "https://apple.com/shop?itscg=30200&itsct=store",
    ),
    (
        "mus.apple.com does not partially match music in bracketed subdomain rule",
        "https://mus.apple.com/us/album/123?itscg=30200",
        "https://mus.apple.com/us/album/123?itscg=30200",
    ),
    (
        "music.applexcom does not match apple.com via unescaped dot",
        "https://music.applexcom/us/album/123?itscg=30200",
        "https://music.applexcom/us/album/123?itscg=30200",
    ),
    (
        "uppercase TV.APPLE.COM matches bracketed subdomain rule case-insensitively",
        "https://TV.APPLE.COM/us/show/example/umc.cmc.123?itscg=30200&itsct=tv_box",
        "https://TV.APPLE.COM/us/show/example/umc.cmc.123",
    ),
    (
        "multiple global * rules are combined across lines",
        "https://example.com/page?pk_vid=1&fbclid=2&_hsenc=3&mc_cid=4&s_cid=5&keep=ok",
        "https://example.com/page?keep=ok",
    ),
]


def run() -> tuple[int, int]:
    compile_shortcut(ROOT / "copy-clean-url.cherri")
    compile_shortcut(TEST_HARNESS_SRC)
    ensure_shortcut_installed(SHORTCUT_NAME, TEST_HARNESS_SHORTCUT)

    rules = RULES_FILE.read_text()
    passed = 0
    failed = 0

    for name, input_url, expected in TEST_CASES:
        actual = run_shortcut_json(SHORTCUT_NAME, {"url": input_url, "rules": rules})
        if actual == expected:
            print(f"PASS: {name}")
            passed += 1
        else:
            print(f"FAIL: {name}")
            print(f"  input:    {input_url}")
            print(f"  expected: {expected}")
            print(f"  actual:   {actual}")
            failed += 1

    return passed, failed


def main() -> int:
    passed, failed = run()
    print(f"\n{passed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
