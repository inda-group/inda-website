// vCard 3.0 for each digital business card: /card/<slug>/contact.vcf
import cards from '../../../data/cards.json';
import { ORG } from '../../../data/card-org.mjs';

export function getStaticPaths() {
  return cards.map((c) => ({ params: { slug: c.slug }, props: { c } }));
}

const esc = (s: string) => String(s).replace(/\\/g, '\\\\').replace(/([,;])/g, '\\$1');

export function GET({ props }: { props: { c: (typeof cards)[number] } }) {
  const c = props.c;
  const lines = [
    'BEGIN:VCARD',
    'VERSION:3.0',
    `N:${esc(c.last)};${esc(c.first)};;;`,
    `FN:${esc(c.first)} ${esc(c.last)}`,
    `ORG:${esc(ORG.name)}`,
    `TITLE:${esc(c.title)}`,
    ...c.phones.map((p) => `TEL;TYPE=${p.type},VOICE:${p.number.replace(/\s/g, '')}`),
    `EMAIL;TYPE=INTERNET,WORK:${c.email}`,
    `ADR;TYPE=WORK:;;${esc(ORG.street)};${esc(ORG.city)};;${ORG.zip};${esc(ORG.country)}`,
    `URL:${ORG.url}`,
    ...(c.linkedin ? [`X-SOCIALPROFILE;TYPE=linkedin:${c.linkedin}`] : []),
    'END:VCARD',
    '',
  ];
  return new Response(lines.join('\r\n'), { headers: { 'Content-Type': 'text/vcard; charset=utf-8' } });
}
