import re
import os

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

coduri_tari = {
    'afghanistan': '+93', 'albania': '+355', 'algeria': '+213', 'andorra': '+376', 'angola': '+244',
    'argentina': '+54', 'armenia': '+374', 'australia': '+61', 'austria': '+43', 'azerbaijan': '+994',
    'bahamas': '+1242', 'bahrain': '+973', 'bangladesh': '+880', 'barbados': '+1246', 'belarus': '+375',
    'belgium': '+32', 'belize': '+501', 'benin': '+229', 'bhutan': '+975', 'bolivia': '+591',
    'bosnia': '+387', 'botswana': '+267', 'brazil': '+55', 'brunei': '+673', 'bulgaria': '+359',
    'burkina faso': '+226', 'burundi': '+257', 'cambodia': '+855', 'cameroon': '+237', 'canada': '+1',
    'cape verde': '+238', 'chad': '+235', 'chile': '+56', 'china': '+86', 'colombia': '+57',
    'comoros': '+269', 'congo': '+242', 'costa rica': '+506', 'croatia': '+385', 'cuba': '+53',
    'cyprus': '+357', 'czech republic': '+420', 'denmark': '+45', 'djibouti': '+253', 'dominica': '+1767',
    'dominican republic': '+1809', 'ecuador': '+593', 'egypt': '+20', 'el salvador': '+503',
    'equatorial guinea': '+240', 'eritrea': '+291', 'estonia': '+372', 'ethiopia': '+251',
    'fiji': '+679', 'finland': '+358', 'france': '+33', 'gabon': '+241', 'gambia': '+220',
    'georgia': '+995', 'germany': '+49', 'ghana': '+233', 'greece': '+30', 'grenada': '+1473',
    'guatemala': '+502', 'guinea': '+224', 'guinea-bissau': '+245', 'guyana': '+592', 'haiti': '+509',
    'honduras': '+504', 'hungary': '+36', 'iceland': '+354', 'india': '+91', 'indonesia': '+62',
    'iran': '+98', 'iraq': '+964', 'ireland': '+353', 'israel': '+972', 'italy': '+39',
    'jamaica': '+1876', 'japan': '+81', 'jordan': '+962', 'kazakhstan': '+7', 'kenya': '+254',
    'kiribati': '+686', 'kuwait': '+965', 'kyrgyzstan': '+996', 'laos': '+856', 'latvia': '+371',
    'lebanon': '+961', 'lesotho': '+266', 'liberia': '+231', 'libya': '+218', 'liechtenstein': '+423',
    'lithuania': '+370', 'luxembourg': '+352', 'madagascar': '+261', 'malawi': '+265', 'malaysia': '+60',
    'maldives': '+960', 'mali': '+223', 'malta': '+356', 'marshall islands': '+692', 'mauritania': '+222',
    'mauritius': '+230', 'mexico': '+52', 'micronesia': '+691', 'moldova': '+373', 'monaco': '+377',
    'mongolia': '+976', 'montenegro': '+382', 'morocco': '+212', 'mozambique': '+258', 'myanmar': '+95',
    'namibia': '+264', 'nauru': '+674', 'nepal': '+977', 'netherlands': '+31', 'new zealand': '+64',
    'nicaragua': '+505', 'niger': '+227', 'nigeria': '+234', 'north korea': '+850', 'north macedonia': '+389',
    'norway': '+47', 'oman': '+968', 'pakistan': '+92', 'palau': '+680', 'palestine': '+970',
    'panama': '+507', 'papua new guinea': '+675', 'paraguay': '+595', 'peru': '+51', 'philippines': '+63',
    'poland': '+48', 'portugal': '+351', 'qatar': '+974', 'romania': '+40', 'russia': '+7',
    'rwanda': '+250', 'saint kitts and nevis': '+1869', 'saint lucia': '+1758', 'saint vincent': '+1784',
    'samoa': '+685', 'san marino': '+378', 'sao tome and principe': '+239', 'saudi arabia': '+966',
    'senegal': '+221', 'serbia': '+381', 'seychelles': '+248', 'sierra leone': '+232', 'singapore': '+65',
    'slovakia': '+421', 'slovenia': '+386', 'solomon islands': '+677', 'somalia': '+252', 'south africa': '+27',
    'south korea': '+82', 'south sudan': '+211', 'spain': '+34', 'sri lanka': '+94', 'sudan': '+249',
    'suriname': '+597', 'sweden': '+46', 'switzerland': '+41', 'syria': '+963', 'taiwan': '+886',
    'tajikistan': '+992', 'tanzania': '+255', 'thailand': '+66', 'timor-leste': '+670', 'togo': '+228',
    'tonga': '+676', 'trinidad and tobago': '+1868', 'tunisia': '+216', 'turkey': '+90', 'turkmenistan': '+993',
    'tuvalu': '+688', 'uganda': '+256', 'ukraine': '+380', 'united arab emirates': '+971',
    'united kingdom': '+44', 'united states': '+1', 'uruguay': '+598', 'uzbekistan': '+998',
    'vanuatu': '+678', 'vatican': '+379', 'venezuela': '+58', 'vietnam': '+84', 'yemen': '+967',
    'zambia': '+260', 'zimbabwe': '+263'
}

informatii_operatori = {
    '+40': {'tara': 'Romania', 'operatori': ['Orange', 'Vodafone', 'Digi Mobil', 'Telekom']},
    '+1': {'tara': 'SUA/Canada', 'operatori': ['AT&T', 'Verizon', 'T-Mobile']},
    '+44': {'tara': 'Regatul Unit', 'operatori': ['EE', 'Vodafone', 'O2', 'Three']},
    '+33': {'tara': 'Franta', 'operatori': ['Orange', 'SFR', 'Bouygues', 'Free']},
    '+49': {'tara': 'Germania', 'operatori': ['Deutsche Telekom', 'Vodafone', 'O2']},
    '+34': {'tara': 'Spania', 'operatori': ['Movistar', 'Vodafone', 'Orange']},
    '+39': {'tara': 'Italia', 'operatori': ['TIM', 'Vodafone', 'WindTre']},
    '+55': {'tara': 'Brazilia', 'operatori': ['Vivo', 'Claro', 'TIM']},
    '+91': {'tara': 'India', 'operatori': ['Airtel', 'Jio', 'Vi']},
    '+86': {'tara': 'China', 'operatori': ['China Mobile', 'China Unicom', 'China Telecom']},
    '+81': {'tara': 'Japonia', 'operatori': ['NTT Docomo', 'SoftBank', 'KDDI']},
    '+82': {'tara': 'Coreea de Sud', 'operatori': ['SK Telecom', 'KT', 'LG U+']},
    '+61': {'tara': 'Australia', 'operatori': ['Telstra', 'Optus', 'Vodafone']},
    '+7': {'tara': 'Rusia', 'operatori': ['MTS', 'Beeline', 'Megafon']},
    '+52': {'tara': 'Mexic', 'operatori': ['Telcel', 'Movistar', 'AT&T']}
}

class XphonenumberosintX:
    def __init__(self):
        self.numar_curent = None
        self.cod_tara = None
        self.informatii = {}
    
    def curata_ecran(self):
        os.system('clear' if os.name == 'posix' else 'cls')
    
    def afiseaza_coduri_tari(self, tara_specifica=None):
        print("="*70)
        print("CODURI TELEFONICE INTERNATIONALE")
        print("="*70)
        
        if tara_specifica:
            tara_cautata = tara_specifica.lower()
            for tara, cod in coduri_tari.items():
                if tara_cautata in tara:
                    print(f"{tara.title():30} -> {cod}")
        else:
            for tara, cod in sorted(coduri_tari.items()):
                print(f"{tara.title():30} -> {cod}")
            print(f"\nTotal tari: {len(coduri_tari)}")
        print("="*70)
    
    def extrage_cod_tara(self, numar):
        for cod in sorted(coduri_tari.values(), key=len, reverse=True):
            if numar.startswith(cod):
                return cod
        return None
    
    def analizeaza_numar(self, numar):
        numar_curat = re.sub(r'[^0-9+]', '', numar)
        
        if not numar_curat.startswith('+'):
            numar_curat = '+' + numar_curat
        
        self.cod_tara = self.extrage_cod_tara(numar_curat)
        
        if not self.cod_tara:
            return False, "Cod de tara nerecunoscut"
        
        numar_local = numar_curat[len(self.cod_tara):]
        
        self.informatii = {
            'numar_complet': numar_curat,
            'cod_tara': self.cod_tara,
            'numar_local': numar_local,
            'lungime': len(numar_local),
            'format': self.ghiceste_formatul(numar_local)
        }
        
        if self.cod_tara in informatii_operatori:
            self.informatii.update(informatii_operatori[self.cod_tara])
        else:
            tara_gasita = None
            for tara, cod in coduri_tari.items():
                if cod == self.cod_tara:
                    tara_gasita = tara.title()
                    break
            self.informatii['tara'] = tara_gasita or 'Necunoscuta'
            self.informatii['operatori'] = ['Informatii nedisponibile']
        
        self.numar_curent = numar_curat
        return True, "Numar valid"
    
    def ghiceste_formatul(self, numar):
        lungime = len(numar)
        if lungime == 9:
            return f"{numar[:4]} {numar[4:7]} {numar[7:]}"
        elif lungime == 10:
            return f"{numar[:4]} {numar[4:6]} {numar[6:]}"
        elif lungime == 8:
            return f"{numar[:3]} {numar[3:6]} {numar[6:]}"
        else:
            return numar
    
    def afiseaza_informatii(self):
        print("="*70)
        print("RAPORT OSINT - NUMAR TELEFON")
        print("="*70)
        
        print(f"\nNUMAR COMPLET: {self.informatii.get('numar_complet', 'N/A')}")
        print(f"COD TARA: {self.informatii.get('cod_tara', 'N/A')}")
        print(f"TARA: {self.informatii.get('tara', 'N/A')}")
        print(f"NUMAR LOCAL: {self.informatii.get('numar_local', 'N/A')}")
        print(f"LUNGIME NUMAR: {self.informatii.get('lungime', 'N/A')} cifre")
        print(f"FORMAT: {self.informatii.get('format', 'N/A')}")
        
        if 'operatori' in self.informatii:
            print(f"OPERATORI POSIBILI: {', '.join(self.informatii['operatori'])}")
        
        print("\n" + "-"*70)
        print("INFORMATII REDACTATE")
        print("-"*70)
        
        numar_redactat = self.informatii.get('numar_complet', '')
        if len(numar_redactat) > 6:
            parte_vizibila = numar_redactat[:3] + numar_redactat[-3:]
            redactat = parte_vizibila[:3] + "***" + parte_vizibila[3:]
            print(f"Versiune redactata: {redactat}")
        
        print(f"Ultimele 3 cifre: {self.informatii.get('numar_local', '')[-3:] if self.informatii.get('numar_local') else 'N/A'}")
        print(f"Prefix local: {self.informatii.get('numar_local', '')[:3] if self.informatii.get('numar_local') else 'N/A'}")
        
        print("\n" + "-"*70)
        print("INFORMATII SUPLIMENTARE")
        print("-"*70)
        
        if self.informatii.get('cod_tara') == '+40':
            print("Romania - Numar valid in sistemul national")
            print("Prefixe operatori: 071-Orange, 072-Vodafone, 074-Telekom, 075-Digi")
        elif self.informatii.get('cod_tara') == '+1':
            print("SUA/Canada - Verificare in baze de date locale")
        elif self.informatii.get('cod_tara') == '+44':
            print("UK - Numar valid in sistemul britanic")
        else:
            print("Numar international - Verificare in baze de date globale")
        
        print("="*70)
    
    def afiseaza_meniu(self):
        print("="*50)
        print("XPHONENUMBEROSINTX - MENIU PRINCIPAL")
        print("="*50)
        print("numeri - arata toate codurile tarilor")
        print("romania - arata doar codul pentru Romania")
        print("setpn:(numar telefon) - analizeaza un numar")
        print("info - arata informatiile despre numarul curent")
        print("clear - sterge ecranul")
        print("exit - inchide programul")
        print("="*50)
    
    def ruleaza(self):
        self.curata_ecran()
        print(ASCII_ART)
        print("\n" + "="*60)
        print("XPHONENUMBEROSINTX - OSINT PENTRU NUMERE TELEFON")
        print("="*60)
        self.afiseaza_meniu()
        
        while True:
            comanda = input("\ncomanda> ").strip().lower()
            
            if comanda == "exit":
                print("[*] Inchidere XphonenumberosintX...")
                break
            
            elif comanda == "help":
                self.afiseaza_meniu()
            
            elif comanda == "clear":
                self.curata_ecran()
                print(ASCII_ART)
                print("\n" + "="*60)
                print("XPHONENUMBEROSINTX - OSINT PENTRU NUMERE TELEFON")
                print("="*60)
                self.afiseaza_meniu()
            
            elif comanda == "numeri":
                self.afiseaza_coduri_tari()
            
            elif comanda == "romania":
                self.afiseaza_coduri_tari("romania")
            
            elif comanda.startswith("setpn:"):
                numar = comanda[6:].strip()
                if numar:
                    valid, mesaj = self.analizeaza_numar(numar)
                    if valid:
                        print(f"[+] {mesaj}")
                        self.afiseaza_informatii()
                    else:
                        print(f"[-] {mesaj}")
                else:
                    print("[-] Introdu un numar valid. Exemplu: setpn:+40712345678")
            
            elif comanda == "info":
                if self.numar_curent:
                    self.afiseaza_informatii()
                else:
                    print("[-] Nu exista un numar setat. Foloseste comanda setpn:")
            
            else:
                print("[-] Comanda necunoscuta. Foloseste 'help'")

if __name__ == "__main__":
    osint = XphonenumberosintX()
    osint.ruleaza()