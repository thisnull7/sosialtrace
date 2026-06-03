#!/usr/bin/env python3
import requests, re, json, sys, os, hashlib, time, concurrent.futures
from bs4 import BeautifulSoup

R = "\033[91m"; G = "\033[92m"; Y = "\033[93m"; B = "\033[94m"
M = "\033[95m"; C = "\033[96m"; W = "\033[97m"; BLD = "\033[1m"
RST = "\033[0m"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; rv:122.0) Gecko/20100101 Firefox/122.0"}
SESSION = requests.Session()
SESSION.headers.update(HEADERS)

def banner():
    print(f"""{R}{BLD}
  ░██████╗ ░█████╗ ░██████╗ ██╗ █████╗ ██╗   ░████████╗██████╗  █████╗  ██████╗███████╗
  ░██╔════╝██╔══██╗██╔════╝ ██║██╔══██╗██║   ╚══██╔══╝██╔══██╗██╔══██╗██╔════╝██╔════╝
  ░███████╗██║   ██║███████╗ ██║███████║██║      ██║   ██████╔╝███████║██║     █████╗  
  ░╚════██║██║   ██║╚════██║ ██║██╔══██║██║      ██║   ██╔══██╗██╔══██║██║     ██╔══╝  
  ░██████║╚██████╔╝███████║ ██║██║  ██║███████╗ ██║   ██║  ██║██║  ██║╚██████╗███████╗
  ░╚═════╝ ╚═════╝ ╚══════╝ ╚═╝╚═╝  ╚═╝╚══════╝ ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝╚══════╝
{RST}""")
    print(f"{R}             ░ FULL‑SPECTRUM OSINT ENGINE  ░")
    print(f"{G}                    Created by null7{RST}\n")
    print(f"{Y}[!] Traces usernames, emails, phones, faces, IPs, domains – all from one terminal.{RST}\n")

def global_is(username):
    print(f"{G}[>]{RST} Checking info‑stealer databases...")
    try:
        r = SESSION.get(f"https://cavalier.hudsonrock.com/api/json/v2/osint-tools/search-by-username?username={username}", timeout=10)
        if r.status_code != 200:
            print(f"{Y}[+]{RST} No stealer records found.\n")
            return
        data = r.json()
        stealers = data.get('stealers', [])
        if not stealers:
            print(f"{Y}[+]{RST} No stealer records found.\n")
            return
        for entry in stealers:
            print(f"{G}[+]{RST} date compromised : {entry.get('date_compromised','')}")
            print(f"{G}[+]{RST} operating system : {entry.get('operating_system','')}")
            print(f"{G}[+]{RST} anti viruses     : {entry.get('antiviruses','')}")
            print(f"{G}[+]{RST} computer name    : {entry.get('computer_name','')}")
            print(f"{G}[+]{RST} ip address       : {entry.get('ip','')}")
            print()
    except Exception as e:
        print(f"{R}[!]{RST} Stealer check error: {e}\n")

SITES = [
    ("Instagram", "https://www.instagram.com/{}", "The link you followed may be broken"),
    ("Facebook", "https://www.facebook.com/{}", "not found"),
    ("Twitter/X", "https://www.twitter.com/{}", "page doesn’t exist"),
    ("YouTube", "https://www.youtube.com/@{}", "Not Found"),
    ("Reddit", "https://www.reddit.com/user/{}", "page not found"),
    ("GitHub", "https://github.com/{}", "404 Not Found"),
    ("Pinterest", "https://www.pinterest.com/{}/", "?show_error"),
    ("TikTok", "https://www.tiktok.com/@{}", "Couldn't find this account"),
    ("Snapchat", "https://www.snapchat.com/add/{}", "This Snapchat account does not exist"),
    ("LinkedIn", "https://www.linkedin.com/in/{}", "Profile not found"),
    ("Telegram", "https://t.me/{}", "tgme_page_title"),
    ("Medium", "https://medium.com/@{}", "404 Not Found"),
    ("VK", "https://vk.com/{}", "page not found"),
    ("Tumblr", "https://{}.tumblr.com", "404 Not Found"),
    ("Flickr", "https://www.flickr.com/people/{}", "Not Found"),
    ("Steam", "https://steamcommunity.com/id/{}", "The specified profile could not be found"),
    ("SoundCloud", "https://soundcloud.com/{}", "404 Not Found"),
    ("Spotify", "https://open.spotify.com/user/{}", "404 Not Found"),
    ("Patreon", "https://www.patreon.com/{}", "404 Not Found"),
    ("Behance", "https://www.behance.net/{}", "404 Not Found"),
    ("Dribbble", "https://dribbble.com/{}", "404 Not Found"),
    ("About.me", "https://about.me/{}", "404 Not Found"),
    ("Keybase", "https://keybase.io/{}", "404 Not Found"),
    ("Foursquare", "https://foursquare.com/{}", "404 Not Found"),
    ("ProductHunt", "https://www.producthunt.com/@{}", "404 Not Found"),
    ("HackerNews", "https://news.ycombinator.com/user?id={}", "No such user"),
    ("DeviantArt", "https://www.deviantart.com/{}", "404 Not Found"),
    ("WordPress", "https://{}.wordpress.com", "Do you want to register"),
    ("Blogger", "https://{}.blogspot.com", "404 Not Found"),
    ("Disqus", "https://disqus.com/{}", "404 NOT FOUND"),
    ("GoodReads", "https://www.goodreads.com/{}", "404 Not Found"),
    ("Instructables", "https://www.instructables.com/member/{}", "404 NOT FOUND"),
    ("AngelList", "https://angel.co/{}", "404 Not Found"),
    ("Last.fm", "https://last.fm/user/{}", "404 Not Found"),
    ("Gravatar", "https://en.gravatar.com/{}", "404 Not Found"),
    ("Pastebin", "https://pastebin.com/u/{}", "location: /index"),
    ("Roblox", "https://www.roblox.com/user.aspx?username={}", "404 Not Found"),
    ("Gumroad", "https://www.gumroad.com/{}", "404 Not Found"),
    ("Wattpad", "https://www.wattpad.com/user/{}", "404 Not Found"),
    ("Canva", "https://www.canva.com/{}", "404 Not Found"),
    ("CreativeMarket", "https://creativemarket.com/{}", "404eef72"),
    ("Trakt", "https://www.trakt.tv/users/{}", "404 Not Found"),
    ("500px", "https://500px.com/{}", "404 Not Found"),
    ("Buzzfeed", "https://buzzfeed.com/{}", "404 Not Found"),
    ("TripAdvisor", "https://tripadvisor.com/members/{}", "404 Not Found"),
    ("Contently", "https://{}.contently.com", "404 Not Found"),
    ("Houzz", "https://houzz.com/user/{}", "an error has occurred"),
    ("blip.fm", "https://blip.fm/{}", "404 Not Found"),
    ("Wikipedia", "https://www.wikipedia.org/wiki/User:{}", "404 Not Found"),
    ("Codecademy", "https://www.codecademy.com/{}", "404 Not Found"),
    ("ReverbNation", "https://www.reverbnation.com/{}", "404 Not Found"),
    ("Bandcamp", "https://www.bandcamp.com/{}", "404 Not Found"),
    ("ColourLovers", "https://www.colourlovers.com/love/{}", "404 Not Found"),
    ("IFTTT", "https://www.ifttt.com/p/{}", "404 Not Found"),
    ("Ebay", "https://www.ebay.com/usr/{}", "eBay Profile - error"),
    ("Slack", "https://{}.slack.com", "404 Not Found"),
    ("OkCupid", "https://www.okcupid.com/profile/{}", "404 Not Found"),
    ("Trip (Skyscanner)", "https://www.trip.skyscanner.com/user/{}", "404 Not Found"),
    ("Ello", "https://ello.co/{}", "404 Not Found"),
    ("Basecamp", "https://{}.basecamphq.com/login", "404 Not Found"),
    ("Vimeo", "https://vimeo.com/{}", "404 Not Found"),
    ("MixCloud", "https://www.mixcloud.com/{}", "error-message"),
    ("Scribd", "https://www.scribd.com/{}", "show_404"),
    ("Badoo", "https://www.badoo.com/en/{}", "404 Not Found"),
    ("BitBucket", "https://bitbucket.org/{}", "404 Not Found"),
    ("CashMe", "https://cash.me/{}", "404 Not Found"),
    ("Kongregate", "https://kongregate.com/accounts/{}", "404 Not Found"),
    ("LiveJournal", "https://{}.livejournal.com", "404 Not Found"),
    ("Newgrounds", "https://{}.newgrounds.com", "404 Not Found"),
    ("Designspiration", "https://www.designspiration.net/{}", "404 Not Found"),
    ("Tracky", "https://tracky.com/user/{}", "profile:username"),
    ("Tripit", "https://www.tripit.com/people/{}#/profile/basic-info", "location: https://www.tripit.com/home"),
    ("HubPages", "https://{}.hubpages.com", "404 Not Found"),
    ("Myspace", "https://myspace.com/{}", "This page is not available"),
    ("Imgur", "https://imgur.com/user/{}", "404 Not Found"),
    ("Venmo", "https://venmo.com/{}", "404 Not Found"),
    ("CashApp", "https://cash.app/{}", "404 Not Found"),
    ("OnlyFans", "https://onlyfans.com/{}", "This page is not available"),
    ("Twitch", "https://www.twitch.tv/{}", "Sorry. Unless you’ve got a time machine, that content is unavailable."),
    ("Periscope", "https://www.periscope.tv/{}", "404 Not Found"),
    ("Fotolog", "https://fotolog.com/{}", "404 Not Found"),
    ("AskFM", "https://ask.fm/{}", "404 Not Found"),
    ("GaiaOnline", "https://www.gaiaonline.com/profiles/{}", "404 Not Found"),
    ("We Heart It", "https://weheartit.com/{}", "404 Not Found"),
    ("YouPic", "https://youpic.com/photographer/{}", "404 Not Found"),
    ("Unsplash", "https://unsplash.com/@{}", "404 Not Found"),
    ("VSCO", "https://vsco.co/{}", "404 Not Found"),
    ("EyeEm", "https://www.eyeem.com/u/{}", "404 Not Found"),
    ("Kickstarter", "https://www.kickstarter.com/profile/{}", "404 Not Found"),
    ("Indiegogo", "https://www.indiegogo.com/individuals/{}", "404 Not Found"),
    ("BandLab", "https://www.bandlab.com/{}", "404 Not Found"),
    ("Letterboxd", "https://letterboxd.com/{}/", "404 Not Found"),
    ("MyAnimeList", "https://myanimelist.net/profile/{}", "404 Not Found"),
    ("AniList", "https://anilist.co/user/{}", "404 Not Found"),
    ("Genius", "https://genius.com/{}", "404 Not Found"),
    ("Deezer", "https://www.deezer.com/profile/{}", "404 Not Found"),
    ("Tidal", "https://tidal.com/browse/user/{}", "404 Not Found"),
    ("Audiomack", "https://audiomack.com/{}", "404 Not Found"),
    ("Shutterstock", "https://www.shutterstock.com/g/{}", "404 Not Found"),
    ("iStock", "https://www.istockphoto.com/portfolio/{}", "404 Not Found"),
    ("Dreamstime", "https://www.dreamstime.com/{}", "404 Not Found"),
    ("Alamy", "https://www.alamy.com/stock-photo/{}", "404 Not Found"),
    ("YouNow", "https://www.younow.com/{}", "404 Not Found"),
    ("Live.me", "https://www.live.me/{}", "404 Not Found"),
    ("Bigo Live", "https://www.bigo.tv/user/{}", "404 Not Found"),
    ("MeetMe", "https://www.meetme.com/member/{}", "404 Not Found"),
    ("Skout", "https://www.skout.com/user/{}", "404 Not Found"),
    ("Tagged", "https://www.tagged.com/{}", "404 Not Found"),
    ("Hi5", "https://www.hi5.com/{}", "404 Not Found"),
    ("BlackPlanet", "https://www.blackplanet.com/{}", "404 Not Found"),
    ("AsianAvenue", "https://www.asianave.com/{}", "404 Not Found"),
    ("Quepasa", "https://www.quepasa.com/{}", "404 Not Found"),
    ("Xanga", "https://www.xanga.com/{}", "404 Not Found"),
    ("Wayn", "https://www.wayn.com/{}", "404 Not Found"),
    ("CouchSurfing", "https://www.couchsurfing.com/people/{}", "404 Not Found"),
    ("Care2", "https://www.care2.com/{}", "404 Not Found"),
    ("Ravelry", "https://www.ravelry.com/people/{}", "404 Not Found"),
    ("LibraryThing", "https://www.librarything.com/profile/{}", "404 Not Found"),
    ("AllTrails", "https://www.alltrails.com/members/{}", "404 Not Found"),
    ("MapMyRun", "https://www.mapmyrun.com/profile/{}", "404 Not Found"),
    ("Strava", "https://www.strava.com/athletes/{}", "404 Not Found"),
    ("MyFitnessPal", "https://www.myfitnesspal.com/profile/{}", "404 Not Found"),
    ("Smule", "https://www.smule.com/{}", "404 Not Found"),
    ("Viki", "https://www.viki.com/users/{}", "404 Not Found"),
    ("Crunchyroll", "https://www.crunchyroll.com/user/{}", "404 Not Found"),
    ("Fandom", "https://www.fandom.com/u/{}", "404 Not Found"),
    ("Inkitt", "https://www.inkitt.com/{}", "404 Not Found"),
    ("Quotev", "https://www.quotev.com/{}", "404 Not Found"),
    ("Archive of Our Own", "https://archiveofourown.org/users/{}", "404 Not Found"),
    ("FanFiction", "https://www.fanfiction.net/u/{}", "404 Not Found"),
]

def username_sweep(username):
    print(f"{G}[>]{RST} Sweeping {len(SITES)} platforms for {username}...\n")

    def check_single_site(site):
        name, url_template, error_str = site
        url = url_template.format(username)
        try:
            r = SESSION.get(url, timeout=5, allow_redirects=False)
            if r.status_code == 404:
                return (name, url, False)
            if error_str.lower() in r.text.lower():
                return (name, url, False)
            if 'location' in r.headers and '/index' in r.headers['location']:
                return (name, url, False)
            return (name, url, True)
        except:
            return (name, url, False)

    found_urls = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
        futures = {executor.submit(check_single_site, site): site for site in SITES}
        for future in concurrent.futures.as_completed(futures):
            name, url, exists = future.result()
            if exists:
                found_urls.append(url)
                print(f"{G}[+]{RST} {name}: {G}Found!{RST} {url}")
            else:
                print(f"{Y}[+]{RST} {name}: {Y}Not Found{RST}")
    print()
    return found_urls

def email_lookup(email):
    print(f"{G}[>]{RST} Email forensics for {email}")
    results = {}
    try:
        h = hashlib.md5(email.strip().lower().encode()).hexdigest()
        r = SESSION.get(f"https://en.gravatar.com/{h}.json", timeout=8)
        if r.status_code == 200:
            d = r.json()
            if 'entry' in d:
                e = d['entry'][0]
                results['gravatar'] = {
                    "name": e.get('displayName',''),
                    "profile": e.get('profileUrl',''),
                    "avatar": e.get('thumbnailUrl','')
                }
                print(f"{G}[+]{RST} Gravatar: {e.get('displayName','')} ({e.get('profileUrl','')})")
    except: pass
    prefix = email.split('@')[0]
    if len(prefix) > 2:
        print(f"{G}[+]{RST} Checking possible accounts from email prefix...")
        for name, url_template, _ in SITES[:20]:
            try:
                url = url_template.format(prefix)
                r = SESSION.head(url, timeout=3)
                if r.status_code == 200:
                    print(f"  {G}►{RST} {name}: {url}")
            except: pass
    domain = email.split('@')[-1]
    print(f"{G}[+]{RST} Domain: {domain}")
    disposable_domains = ["mailinator.com","guerrillamail.com","10minutemail.com","temp-mail.org"]
    if domain in disposable_domains:
        print(f"{Y}[+]{RST} Disposable email provider.")
    return results

try:
    import phonenumbers
    from phonenumbers import carrier, geocoder, timezone
    PHONE_LIB = True
except:
    PHONE_LIB = False

def phone_lookup(phone):
    print(f"{G}[>]{RST} Phone intel for {phone}")
    clean = re.sub(r'[^+\d]', '', phone)
    print(f"{G}[+]{RST} Normalized: {clean}")
    carrier_name = 'Unknown'
    if PHONE_LIB:
        try:
            pn = phonenumbers.parse(phone, None)
            print(f"{G}[+]{RST} Country: {geocoder.country_name_for_number(pn, 'en')}")
            print(f"{G}[+]{RST} Valid: {phonenumbers.is_valid_number(pn)}")
            print(f"{G}[+]{RST} Carrier: {carrier.name_for_number(pn, 'en')}")
            print(f"{G}[+]{RST} Timezone: {timezone.time_zones_for_number(pn)}")
            print(f"{G}[+]{RST} Location: {geocoder.description_for_number(pn, 'en')}")
            return
        except Exception as e:
            print(f"{R}[!]{RST} Advanced parsing failed ({e}). Falling back to manual.")
    local = clean
    if clean.startswith('+62'):
        local = '0' + clean[3:]
        country = 'Indonesia'
    elif clean.startswith('62'):
        local = '0' + clean[2:]
        country = 'Indonesia'
    elif clean.startswith('+'):
        country_code = clean[:3]
        country = f"Country code {country_code}"
        local = clean
    else:
        country = "Unknown (use international format +XX...)"
        local = clean
    print(f"{G}[+]{RST} Possible country: {country}")
    PREFIX_MAP = {
        '0811':'Telkomsel','0812':'Telkomsel','0813':'Telkomsel','0821':'Telkomsel','0822':'Telkomsel',
        '0852':'Telkomsel','0853':'Telkomsel','0851':'Telkomsel',
        '0814':'Indosat','0815':'Indosat','0816':'Indosat','0855':'Indosat','0856':'Indosat','0857':'Indosat',
        '0817':'XL','0818':'XL','0819':'XL','0859':'XL','0877':'XL','0878':'XL',
        '0838':'AXIS','0831':'AXIS','0832':'AXIS',
        '0881':'Smartfren','0882':'Smartfren','0883':'Smartfren','0884':'Smartfren',
        '0895':'Three','0896':'Three','0897':'Three','0898':'Three','0899':'Three'
    }
    if len(local) >= 4:
        prefix = local[:4]
        carrier_name = PREFIX_MAP.get(prefix, 'Unknown')
        print(f"{G}[+]{RST} Manual carrier (Indonesia): {carrier_name}")
    else:
        print(f"{Y}[+]{RST} Carrier detection not possible (number too short).")
    print(f"{G}[+]{RST} National format: {local}")

def reverse_image(url):
    print(f"{G}[+]{RST} Reverse image search links:")
    google = f"https://lens.google.com/uploadbyurl?url={url}"
    yandex = f"https://yandex.com/images/search?rpt=imageview&url={url}"
    tineye = f"https://tineye.com/search?url={url}"
    bing = f"https://www.bing.com/images/search?q=imgurl:{url}&view=detailv2"
    print(f"  Google Lens: {google}")
    print(f"  Yandex: {yandex}")
    print(f"  TinEye: {tineye}")
    print(f"  Bing: {bing}")

def name_search(name):
    print(f"{G}[>]{RST} Searching name '{name}' across the web...")
    query = name.replace(' ', '+')
    dorks = [
        f"site:instagram.com \"{name}\"",
        f"site:facebook.com \"{name}\"",
        f"site:twitter.com \"{name}\"",
        f"site:linkedin.com \"{name}\"",
        f"intitle:\"{name}\"",
    ]
    for dork in dorks:
        search_url = f"https://www.google.com/search?q={dork}"
        print(f"{G}[+]{RST} Google dork: {search_url}")
    try:
        r = SESSION.get(f"https://lite.duckduckgo.com/lite/?q={query}", timeout=8)
        soup = BeautifulSoup(r.text, 'html.parser')
        links = soup.find_all('a', class_='result-link')
        print(f"{G}[+]{RST} DuckDuckGo snippets:")
        for a in links[:5]:
            print(f"  {C}►{RST} {a.text.strip()} : {a['href']}")
    except: pass
    print()

def ip_lookup(ip):
    print(f"{G}[>]{RST} IP intelligence for {ip}")
    try:
        r = SESSION.get(f"http://ip-api.com/json/{ip}", timeout=8)
        if r.status_code == 200:
            data = r.json()
            if data.get('status') == 'success':
                for key in ('country','regionName','city','zip','lat','lon','isp','org','as','query'):
                    if data.get(key):
                        print(f"{G}[+]{RST} {key}: {data[key]}")
            else:
                print(f"{Y}[+]{RST} IP lookup failed: {data.get('message')}")
    except Exception as e:
        print(f"{R}[!]{RST} IP error: {e}")

def whois_lookup(domain):
    print(f"{G}[>]{RST} WHOIS info for {domain}")
    try:
        r = SESSION.get(f"https://api.whoapi.com/?apikey=demo&r=whois&domain={domain}", timeout=10)
        if r.status_code == 200:
            data = r.json()
            if data.get('status') == 'ok':
                whois_text = data.get('data', 'No data returned')
                lines = whois_text.split('\n')
                for line in lines:
                    if any(k in line.lower() for k in ['registrar','creation','expir','name server','dns']):
                        print(f"{G}[+]{RST} {line.strip()}")
                print(f"{G}[+]{RST} (Full WHOIS snippet available – use dedicated whois tool for complete data.)")
            else:
                print(f"{Y}[+]{RST} WHOIS failed: {data.get('message')}")
        else:
            print(f"{Y}[+]{RST} WHOIS service unavailable.")
    except Exception as e:
        print(f"{R}[!]{RST} WHOIS error: {e}")

def download_pfp(url, username):
    try:
        print(f"{G}[>]{RST} Trying to grab profile picture from {url}")
        r = SESSION.get(url, stream=True, timeout=8)
        if r.status_code == 200:
            ext = url.split('.')[-1].split('?')[0]
            if ext not in ('jpg','jpeg','png','gif','webp'):
                ext = 'jpg'
            filename = f"{username}_pfp.{ext}"
            with open(filename, 'wb') as f:
                for chunk in r.iter_content(1024):
                    f.write(chunk)
            print(f"{G}[+]{RST} Saved profile picture as {filename}")
        else:
            print(f"{Y}[+]{RST} Could not download image (status {r.status_code}).")
    except Exception as e:
        print(f"{R}[!]{RST} Download failed: {e}")

def main():
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')
        banner()
        print(f"{G}  [1] Username Hunt (150+ sites)")
        print(f"  [2] Email Forensics")
        print(f"  [3] Phone Intel")
        print(f"  [4] Reverse Image Search")
        print(f"  [5] Full Dossier (1+2+3+4)")
        print(f"  [6] Name Search (Google dorks)")
        print(f"  [7] IP Address Lookup")
        print(f"  [8] Domain WHOIS")
        print(f"  [9] Grab Profile Picture (from URL)")
        print(f"  [0] Exit{RST}")
        choice = input(f"\n{M}  ► {RST}").strip()

        if choice == '0':
            print(f"{R}[!]{RST} Exiting SosialTrace. Stay hidden.")
            break

        if choice == '1':
            username = input(f"{R}  USERNAME: {RST}").strip()
            if username:
                global_is(username)
                found = username_sweep(username)
                if found:
                    with open(f"{username}.txt", "w") as f:
                        f.write("\n".join(found))
                    print(f"{G}[+] Saved {len(found)} profiles to {username}.txt{RST}")

        elif choice == '2':
            email = input(f"{R}  EMAIL: {RST}").strip()
            email_lookup(email)

        elif choice == '3':
            phone = input(f"{R}  PHONE (e.g. +62812...): {RST}").strip()
            phone_lookup(phone)

        elif choice == '4':
            img = input(f"{R}  IMAGE URL: {RST}").strip()
            reverse_image(img)

        elif choice == '5':
            target = input(f"{R}  USERNAME: {RST}").strip()
            email = input(f"{R}  EMAIL (optional): {RST}").strip()
            phone = input(f"{R}  PHONE (optional): {RST}").strip()
            img = input(f"{R}  IMAGE URL (optional): {RST}").strip()
            if target:
                global_is(target)
                username_sweep(target)
            if email:
                email_lookup(email)
            if phone:
                phone_lookup(phone)
            if img:
                reverse_image(img)

        elif choice == '6':
            name = input(f"{R}  FULL NAME: {RST}").strip()
            if name:
                name_search(name)

        elif choice == '7':
            ip = input(f"{R}  IP ADDRESS: {RST}").strip()
            if ip:
                ip_lookup(ip)

        elif choice == '8':
            domain = input(f"{R}  DOMAIN (e.g. example.com): {RST}").strip()
            if domain:
                whois_lookup(domain)

        elif choice == '9':
            url = input(f"{R}  PROFILE URL: {RST}").strip()
            user = input(f"{R}  USERNAME (for file name): {RST}").strip()
            if url and user:
                download_pfp(url, user)

        else:
            print(f"{R}[!]{RST} Invalid option.")

        input(f"\n{Y}[ENTER] to return to home...{RST}")

if __name__ == "__main__":
    main()