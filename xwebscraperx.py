import requests
from bs4 import BeautifulSoup
import json
import csv
import time

ASCII_ART = r"""
(()<>^^*++=~~~---:::::::::--~~~=++*^^><((
()<>^**+=~~--::::...~....::::--~~=++*^><))
)<>^*++=~--::......^~........::--~==+*^><<
<>^*+=~~-::........<~-.........::-~~=+*^><
>^*+=~--::........*.:(...........:--~=+*^>
^*<%@@@@@@%#+.....].:[............::-~=+*
^**^^)@@@@@@@@@@#.<.~{.............:-~~++*
*+=~-:.....{@@@@@[-...=+............:-~=+*
+=~-::.........}#@..@*}@@@@@@<:.....::-~=+
+=~-:............]..((+@@#%#.:^.....::-~=+
+=~-:...........@^:-.........#=.....::-~=+
+~-::......-.-<..............@......::-~=+
=~-::...):...............~~.........::--=+
+~-::....[...........]).............::-~=+
+=~-::...(......}]..%@[.............::-~=+
+=~-::...~{%@@@@@-..@@[:@@>.........::-~=+
+=~-::.........>@=..@@[:@@@@*......::-~=+*
*+=~-::........-(^........^<]:.....::-~=+*
*+=~-::...~--.<............~^.....::-~=+*^
^*+=~-:::.=................^~...::--~~=+*^
>^*+=~--::+-..........>^%@@@@@::::-~~=+*^>
>>^*+=~~-::)~.:-{+..<@%>@@@@@@@@@@<+*^>]@<
<>>^*+=~~--=@%}@@]::%@%*@@@@@@@@@@@@@(>>()
)<<>^*+==~~-:::>@{~-@@%)-::---~+[@@@@@%))(
())<>^^*++==~~-=@@@]~@@@---~~~==+*^^><)(]]
[]()<<>^^*++++=@@@%]>()<+~~=++**^^><))(][}
}[[]()<<>^^^**+**>>>>^*++++**^^>><)(]][{{
{}[[]())<<>>^^**+++++++****^^>><<)(]][}{{#
"""

class XWebScraperX:
    def __init__(self):
        self.url = None
        self.soup = None
        self.date_extrase = {}
    
    def set_url(self, url):
        if not url.startswith('http'):
            url = 'https://' + url
        self.url = url
        return self
    
    def incarca_site(self):
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            print(f"[*] Se incarca {self.url}...")
            response = requests.get(self.url, headers=headers, timeout=10)
            response.raise_for_status()
            self.soup = BeautifulSoup(response.text, 'html.parser')
            print(f"[+] Site incarcat cu succes")
            return True
        except Exception as e:
            print(f"[-] Eroare: {e}")
            return False
    
    def extrage_titlu(self):
        titlu = self.soup.title.string if self.soup.title else "N/A"
        self.date_extrase['titlu'] = titlu
        return titlu
    
    def extrage_toate_linkurile(self):
        linkuri = []
        for a in self.soup.find_all('a', href=True):
            link = {
                'text': a.get_text(strip=True)[:50],
                'url': a['href']
            }
            linkuri.append(link)
        self.date_extrase['linkuri'] = linkuri
        return linkuri
    
    def extrage_toate_imaginile(self):
        imagini = []
        for img in self.soup.find_all('img', src=True):
            imagine = {
                'src': img['src'],
                'alt': img.get('alt', ''),
                'titlu': img.get('title', '')
            }
            imagini.append(imagine)
        self.date_extrase['imagini'] = imagini
        return imagini
    
    def extrage_paragrafe(self):
        paragrafe = []
        for p in self.soup.find_all('p'):
            text = p.get_text(strip=True)
            if text:
                paragrafe.append(text)
        self.date_extrase['paragrafe'] = paragrafe
        return paragrafe
    
    def extrage_antete(self):
        antete = []
        for h in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
            for tag in self.soup.find_all(h):
                antete.append({
                    'nivel': h,
                    'text': tag.get_text(strip=True)
                })
        self.date_extrase['antete'] = antete
        return antete
    
    def extrage_formulare(self):
        formulare = []
        for form in self.soup.find_all('form'):
            inputs = []
            for inp in form.find_all(['input', 'textarea', 'select', 'button']):
                inputs.append({
                    'tip': inp.name,
                    'nume': inp.get('name', ''),
                    'id': inp.get('id', ''),
                    'tip_input': inp.get('type', '')
                })
            formulare.append({
                'actiune': form.get('action', ''),
                'metoda': form.get('method', 'get'),
                'inputuri': inputs
            })
        self.date_extrase['formulare'] = formulare
        return formulare
    
    def extrage_meta(self):
        meta = {}
        for tag in self.soup.find_all('meta'):
            nume = tag.get('name') or tag.get('property')
            if nume:
                meta[nume] = tag.get('content', '')
        self.date_extrase['meta'] = meta
        return meta
    
    def extrage_tot(self):
        print("[*] Se extrag toate datele...")
        self.extrage_titlu()
        self.extrage_meta()
        self.extrage_antete()
        self.extrage_paragrafe()
        self.extrage_toate_linkurile()
        self.extrage_toate_imaginile()
        self.extrage_formulare()
        print(f"[+] Extrase {len(self.date_extrase.get('linkuri', []))} linkuri")
        print(f"[+] Extrase {len(self.date_extrase.get('imagini', []))} imagini")
        print(f"[+] Extrase {len(self.date_extrase.get('paragrafe', []))} paragrafe")
        print(f"[+] Gasite {len(self.date_extrase.get('formulare', []))} formulare")
        return self.date_extrase
    
    def salveaza_json(self, nume_fisier='date_extrase.json'):
        with open(nume_fisier, 'w', encoding='utf-8') as f:
            json.dump(self.date_extrase, f, indent=2, ensure_ascii=False)
        print(f"[+] Date salvate in {nume_fisier}")
    
    def salveaza_csv(self, nume_fisier='linkuri_extrase.csv'):
        if 'linkuri' in self.date_extrase:
            with open(nume_fisier, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Text', 'URL'])
                for link in self.date_extrase['linkuri']:
                    writer.writerow([link['text'], link['url']])
            print(f"[+] Linkuri salvate in {nume_fisier}")
    
    def afiseaza_rezumat(self):
        print("\n" + "="*60)
        print("REZUMAT SITE WEB")
        print("="*60)
        print(f"URL: {self.url}")
        print(f"Titlu: {self.date_extrase.get('titlu', 'N/A')}")
        print(f"Linkuri: {len(self.date_extrase.get('linkuri', []))}")
        print(f"Imagini: {len(self.date_extrase.get('imagini', []))}")
        print(f"Paragrafe: {len(self.date_extrase.get('paragrafe', []))}")
        print(f"Formulare: {len(self.date_extrase.get('formulare', []))}")
        
        if 'antete' in self.date_extrase:
            print("\nANTETE PRINCIPALE:")
            for antet in self.date_extrase['antete'][:5]:
                print(f"  {antet['nivel']}: {antet['text'][:50]}")
        
        if 'linkuri' in self.date_extrase and self.date_extrase['linkuri']:
            print("\nPRIMELE 5 LINKURI:")
            for link in self.date_extrase['linkuri'][:5]:
                print(f"  - {link['text'][:30]} -> {link['url'][:50]}")
        
        if 'meta' in self.date_extrase:
            print("\nMETA DATE:")
            for cheie, valoare in list(self.date_extrase['meta'].items())[:5]:
                print(f"  {cheie}: {valoare[:50]}")
        
        print("="*60 + "\n")

def afiseaza_meniu():
    print("\n" + "="*50)
    print("XWebScraperX")
    print("="*50)
    print("1. Extrage totul de pe un site")
    print("2. Extrage doar linkuri")
    print("3. Extrage doar imagini")
    print("4. Extrage doar paragrafe")
    print("5. Extrage formulare")
    print("6. Salveaza date in JSON")
    print("7. Salveaza linkuri in CSV")
    print("8. Afiseaza rezumat")
    print("9. Schimba URL")
    print("10. Exit")
    print("="*50)

def porneste():
    print(ASCII_ART)
    print("\n" + "="*60)
    print("XWebScraperX")
    print("="*60)
    
    scraper = XWebScraperX()
    
    url_initial = input("\nIntrodu URL-ul site-ului: ").strip()
    if not scraper.set_url(url_initial).incarca_site():
        return
    
    while True:
        afiseaza_meniu()
        optiune = input("\nAlege optiunea: ").strip()
        
        if optiune == '1':
            scraper.extrage_tot()
            scraper.afiseaza_rezumat()
        
        elif optiune == '2':
            linkuri = scraper.extrage_toate_linkurile()
            print(f"\n[+] Gasite {len(linkuri)} linkuri:")
            for i, link in enumerate(linkuri[:20], 1):
                print(f"{i}. {link['text'][:50]} -> {link['url'][:80]}")
        
        elif optiune == '3':
            imagini = scraper.extrage_toate_imaginile()
            print(f"\n[+] Gasite {len(imagini)} imagini:")
            for i, img in enumerate(imagini[:10], 1):
                print(f"{i}. Sursa: {img['src'][:80]}")
                if img['alt']:
                    print(f"   Alt: {img['alt'][:50]}")
        
        elif optiune == '4':
            paragrafe = scraper.extrage_paragrafe()
            print(f"\n[+] Gasite {len(paragrafe)} paragrafe:")
            for i, p in enumerate(paragrafe[:10], 1):
                print(f"{i}. {p[:200]}...")
        
        elif optiune == '5':
            formulare = scraper.extrage_formulare()
            print(f"\n[+] Gasite {len(formulare)} formulare:")
            for i, form in enumerate(formulare, 1):
                print(f"{i}. Actiune: {form['actiune']}, Metoda: {form['metoda']}")
                print(f"   Inputuri: {len(form['inputuri'])}")
        
        elif optiune == '6':
            if scraper.date_extrase:
                scraper.salveaza_json()
            else:
                print("[-] Extrage mai intai datele (optiunea 1)")
        
        elif optiune == '7':
            if 'linkuri' in scraper.date_extrase:
                scraper.salveaza_csv()
            else:
                print("[-] Extrage mai intai linkurile")
        
        elif optiune == '8':
            if scraper.date_extrase:
                scraper.afiseaza_rezumat()
            else:
                print("[-] Extrage mai intai datele (optiunea 1)")
        
        elif optiune == '9':
            url_nou = input("URL nou: ").strip()
            if scraper.set_url(url_nou).incarca_site():
                scraper.date_extrase = {}
                print("[+] URL schimbat cu succes")
        
        elif optiune == '10':
            print("[*] Inchidere XWebScraperX...")
            break
        
        else:
            print("[-] Optiune invalida")

porneste()
