# INDA, 7 Dec 2026: the countries INDA has worked in (Europe only) and the sentence on new markets.
# Track record "Where we have worked" (lead, Europe card, globe) and Our story (Industries and regions).
import re, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'site', 'src', 'pages')
T = {
 'en': dict(s='With an established presence in the European market, INDA Group is actively exploring new business opportunities and strategic partnerships in international markets, including North America, the Middle East and Africa.',
   c=['Austria', 'Germany', 'Switzerland', 'the Netherlands', 'Belgium', 'the United Kingdom', 'France', 'Italy', 'Denmark', 'Slovenia', 'the Czech Republic', 'Greece', 'Cyprus', 'Malta', 'Bosnia and Herzegovina', 'Albania'],
   n='16 countries', eu='Europe', new='New markets', me='Middle East', af='Africa', txt='New business opportunities and strategic partnerships.',
   leg='New markets we are exploring', row='Europe (established presence). New markets: North America, the Middle East, Africa'),
 'de': dict(s='Mit einer etablierten Präsenz auf dem europäischen Markt sondiert die INDA Group aktiv neue Geschäftsmöglichkeiten und strategische Partnerschaften auf internationalen Märkten, darunter Nordamerika, der Nahe Osten und Afrika.',
   c=['Österreich', 'Deutschland', 'Schweiz', 'Niederlande', 'Belgien', 'Vereinigtes Königreich', 'Frankreich', 'Italien', 'Dänemark', 'Slowenien', 'Tschechien', 'Griechenland', 'Zypern', 'Malta', 'Bosnien und Herzegowina', 'Albanien'],
   n='16 Länder', eu='Europa', new='Neue Märkte', me='Naher Osten', af='Afrika', txt='Neue Geschäftsmöglichkeiten und strategische Partnerschaften.',
   leg='Neue Märkte, die wir sondieren', row='Europa (etablierte Präsenz). Neue Märkte: Nordamerika, Naher Osten, Afrika'),
 'es': dict(s='Con una presencia consolidada en el mercado europeo, INDA Group explora activamente nuevas oportunidades de negocio y alianzas estratégicas en mercados internacionales, como Norteamérica, Oriente Medio y África.',
   c=['Austria', 'Alemania', 'Suiza', 'Países Bajos', 'Bélgica', 'Reino Unido', 'Francia', 'Italia', 'Dinamarca', 'Eslovenia', 'Chequia', 'Grecia', 'Chipre', 'Malta', 'Bosnia y Herzegovina', 'Albania'],
   n='16 países', eu='Europa', new='Nuevos mercados', me='Oriente Medio', af='África', txt='Nuevas oportunidades de negocio y alianzas estratégicas.',
   leg='Nuevos mercados que exploramos', row='Europa (presencia consolidada). Nuevos mercados: Norteamérica, Oriente Medio, África'),
 'fr': dict(s='Forte d’une présence établie sur le marché européen, INDA Group explore activement de nouvelles opportunités commerciales et des partenariats stratégiques sur les marchés internationaux, notamment en Amérique du Nord, au Moyen-Orient et en Afrique.',
   c=['Autriche', 'Allemagne', 'Suisse', 'Pays-Bas', 'Belgique', 'Royaume-Uni', 'France', 'Italie', 'Danemark', 'Slovénie', 'Tchéquie', 'Grèce', 'Chypre', 'Malte', 'Bosnie-Herzégovine', 'Albanie'],
   n='16 pays', eu='Europe', new='Nouveaux marchés', me='Moyen-Orient', af='Afrique', txt='Nouvelles opportunités commerciales et partenariats stratégiques.',
   leg='Nouveaux marchés que nous explorons', row='Europe (présence établie). Nouveaux marchés : Amérique du Nord, Moyen-Orient, Afrique'),
 'sr': dict(s='Sa čvrstim prisustvom na evropskom tržištu, INDA Group aktivno istražuje nove poslovne prilike i strateška partnerstva na međunarodnim tržištima, uključujući Severnu Ameriku, Bliski istok i Afriku.',
   c=['Austrija', 'Nemačka', 'Švajcarska', 'Holandija', 'Belgija', 'Ujedinjeno Kraljevstvo', 'Francuska', 'Italija', 'Danska', 'Slovenija', 'Češka', 'Grčka', 'Kipar', 'Malta', 'Bosna i Hercegovina', 'Albanija'],
   n='16 zemalja', eu='Evropa', new='Nova tržišta', me='Bliski istok', af='Afrika', txt='Nove poslovne prilike i strateška partnerstva.',
   leg='Nova tržišta koja istražujemo', row='Evropa (čvrsto prisustvo). Nova tržišta: Severna Amerika, Bliski istok, Afrika'),
}
MARKETS = '[["Belgrade",20.46,44.8],["Vienna",16.37,48.21],["Frankfurt",8.68,50.11],["Zurich",8.54,47.38],["Amsterdam",4.9,52.37],["Brussels",4.35,50.85],["London",-0.13,51.5],["Paris",2.35,48.86],["Milan",9.19,45.46],["Copenhagen",12.57,55.68],["Ljubljana",14.51,46.06],["Prague",14.42,50.08],["Athens",23.73,37.98],["Nicosia",33.38,35.19],["Valletta",14.51,35.9],["Sarajevo",18.41,43.86],["Tirana",19.82,41.33]]'

for l, t in T.items():
    pre = '' if l == 'en' else f'{l}/'
    # Track record
    f = f'{ROOT}/{pre}track-record/index.astro'; s = open(f, encoding='utf-8').read()
    s = re.sub(r'(regions-map__head"> <p class="eyebrow">[^<]*</p><h2>[^<]*</h2> )<p class="lead">[^<]*</p>', lambda m: m.group(1) + f'<p class="lead">{t["s"]}</p>', s)
    s = re.sub(r'(<ul class="regions-map__legend">.*?<i class="l-mk"></i>[^<]*</li>)(<li><i class="l-ex"></i>[^<]*</li>)?</ul>',
               lambda m: m.group(1) + f'<li><i class="l-ex"></i>{t["leg"]}</li></ul>', s, flags=re.S)
    lis = ''.join(f'<li>{c}</li>' for c in t['c'])
    s = re.sub(r'(data-region="1"[\s\S]*?<p class="rcard__count">)[^<]*(</p><h3>)[^<]*(</h3>)<ul class="rcard__list">[\s\S]*?</ul>',
               lambda m: m.group(1) + t['n'] + m.group(2) + t['eu'] + m.group(3) + f'<ul class="rcard__list">{lis}</ul>', s, count=1)
    for r, h in (('2', t['me']), ('3', t['af'])):
        s = re.sub(r'(data-region="' + r + r'"[\s\S]*?<p class="rcard__count">)[^<]*(</p><h3>)[^<]*(</h3>)(?:<ul class="rcard__list">[\s\S]*?</ul>|<p class="rcard__text">[^<]*</p>)',
                   lambda m: m.group(1) + t['new'] + m.group(2) + h + m.group(3) + f'<p class="rcard__text">{t["txt"]}</p>', s, count=1)
        s = s.replace(f'data-region="{r}" tabindex', f'data-region="{r}" data-explore tabindex') if 'data-explore' not in s.split(f'data-region="{r}"')[1][:20] else s
    s = re.sub(r'const markets = \[\[.*?\]\];', 'const markets = ' + MARKETS + ';', s, count=1)
    # Middle East and Africa: shown as new markets (softer dots), not as markets worked in
    s = s.replace("      ctx.fillStyle = cls[i] ? `rgba(${C.hl},${Math.min(1, a * hA)})` : `rgba(${C.land},${a * C.landA})`;",
                  "      const ex = cls[i] > 1 ? 0.45 : 1; // 2 Middle East, 3 Africa: new markets, softer\n      ctx.fillStyle = cls[i] ? `rgba(${C.hl},${Math.min(1, a * hA * ex)})` : `rgba(${C.land},${a * C.landA})`;")
    open(f, 'w', encoding='utf-8').write(s)
    # Our story
    f = f'{ROOT}/{pre}about/index.astro'; a = open(f, encoding='utf-8').read()
    a = re.sub(r'(<p class="eyebrow">[^<]*</p><h2>[^<]*</h2></div>)(?: <p class="lead">[^<]*</p>)? (</div> <div class="table-wrap">)',
               lambda m: m.group(1) + f' <p class="lead">{t["s"]}</p> ' + m.group(2), a, count=1)
    a = re.sub(r'(<tr><td>[^<]*</td><td colspan="2">)[^<]*(</td></tr> </tbody>)', lambda m: m.group(1) + t['row'] + m.group(2), a, count=1)
    open(f, 'w', encoding='utf-8').write(a)
print('ok')
