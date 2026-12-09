// Email signatures for INDA, built from the same data as the digital business cards
// (site/src/data/cards.json for people, site/src/data/card-org.mjs for the company).
// Table HTML with inline styles: pastes cleanly into Gmail, Outlook and Apple Mail.
// Fallback is Arial everywhere: Courier New made the role label look like a typewriter.
// The logo loads from https://inda-group.com/email/inda-logo.png.
import { ORG } from '../../../site/src/data/card-org.mjs';

const F = "font-family:'IBM Plex Sans',Arial,Helvetica,sans-serif";
// Role label: IBM Plex Mono where installed, otherwise Arial (never Courier New), same spaced caps
const L = "font-family:'IBM Plex Mono',Arial,Helvetica,sans-serif";
const INK = '#0d0e12', BLUE = '#0078aa', MUTED = '#565a63', LINE = '#dfe4e4';
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const tel = (n) => `<a href="tel:${n.replace(/\s/g, '')}" style="${F};color:${INK};text-decoration:none">${esc(n).replace(/ /g, '&nbsp;')}</a>`;
const link = (href, text, color = BLUE) => `<a href="${esc(href)}" style="${F};color:${color};text-decoration:none">${esc(text)}</a>`;
const SEP = ' &nbsp;·&nbsp; ';
export const ADDRESS = `${ORG.street}, ${ORG.zip} ${ORG.city}, ${ORG.country}`;

function table(name, role, lines) {
  return `<table cellpadding="0" cellspacing="0" border="0" role="presentation" style="border-collapse:collapse;${F};color:${INK}">
<tr><td style="padding:0 0 10px 0"><div style="${F};font-size:15px;line-height:20px;font-weight:500;color:${INK}">${esc(name)}</div>
<div style="${L};font-size:10px;line-height:16px;letter-spacing:1.2px;font-weight:500;text-transform:uppercase;color:${BLUE}">${esc(role)}</div></td></tr>
<tr><td style="padding:0 0 10px 0;border-top:1px solid ${LINE};line-height:0;font-size:0">&nbsp;</td></tr>
<tr><td style="padding:0 0 8px 0"><a href="${ORG.url}"><img src="${ORG.url}email/inda-logo.png" width="105" height="20" alt="INDA Group" style="display:block;border:0;width:105px;height:20px"></a></td></tr>
<tr><td style="${F};font-size:12px;line-height:18px;color:${INK}">${lines.join('<br>\n')}</td></tr>
</table>`;
}

const companyLines = () => [
  link(ORG.url, 'inda-group.com') + SEP + link(ORG.linkedin, 'LinkedIn'),
  `<span style="${F};color:${MUTED}">${esc(ORG.name)} · ${esc(ADDRESS)}</span>`,
];

// One person from cards.json
export function personSignature(c) {
  const mobile = c.phones.find((p) => p.type === 'CELL');
  const office = c.phones.find((p) => p.type === 'WORK')?.number || ORG.phone;
  const phones = [mobile && `M&nbsp;${tel(mobile.number)}`, `T&nbsp;${tel(office)}`].filter(Boolean).join(SEP);
  return table(`${c.first} ${c.last}`, c.title, [phones, link(`mailto:${c.email}`, c.email, INK), ...companyLines()]);
}

// Shared mailbox (info@): company details only
export function companySignature() {
  return table('INDA Group', 'Core banking · SAP · PMaaS · IT outsourcing',
    [`T&nbsp;${tel(ORG.phone)}`, link(`mailto:${ORG.email}`, ORG.email, INK), ...companyLines()]);
}

export const signatureFile = (title, sig) =>
  `<!doctype html><html><head><meta charset="utf-8"><title>${esc(title)}</title></head><body style="margin:24px;background:#fff">\n${sig}\n</body></html>\n`;
