// WebMCP (https://webmachinelearning.github.io/webmcp/): site tools for AI agents in the browser.
// Read-only tools plus one that opens the contact form. Nothing is sent on anyone's behalf here;
// the contact form itself is exposed declaratively on /contact/ (toolname="contact_inda_group").
(function () {
  var mc = document.modelContext || navigator.modelContext;
  if (!mc || typeof mc.registerTool !== 'function') return;
  var m = location.pathname.match(/^\/(de|es|fr|it|sr)\//);
  var prefix = m ? '/' + m[1] : '';
  var ctl = new AbortController();
  var md = function (path) {
    return fetch(path, { headers: { Accept: 'text/markdown' } }).then(function (r) {
      if (!r.ok) throw new Error('No page at ' + path + ' (HTTP ' + r.status + ')');
      return r.text();
    });
  };
  var tools = [
    {
      name: 'get_inda_group_overview',
      title: 'INDA Group overview',
      description: 'Returns the INDA Group site guide (llms.txt) in Markdown: what the company does, when to use it, all services, industries, case studies and contact details.',
      inputSchema: { type: 'object', properties: {} },
      annotations: { readOnlyHint: true },
      execute: function () { return md('/llms.txt').then(function (t) { return { markdown: t }; }); }
    },
    {
      name: 'get_inda_group_page',
      title: 'Read an INDA Group page',
      description: 'Returns one page of inda-group.com as Markdown. Pass the page path, for example /services/sap-consulting/ or /track-record/. Paths are listed in the overview and in /sitemap.xml.',
      inputSchema: {
        type: 'object',
        properties: { path: { type: 'string', description: 'Page path on inda-group.com, starting and ending with /', pattern: '^/[a-z0-9/-]*$' } },
        required: ['path']
      },
      annotations: { readOnlyHint: true },
      execute: function (input) {
        var p = String((input && input.path) || '');
        if (!/^\/[a-z0-9\/-]*$/.test(p) || p.indexOf('//') !== -1) return Promise.reject(new Error('path must look like /services/core-banking/'));
        if (p.slice(-1) !== '/') p += '/';
        return md(p + 'index.md').then(function (t) { return { url: location.origin + p, markdown: t }; });
      }
    },
    {
      name: 'open_inda_group_contact_form',
      title: 'Open the INDA Group contact form',
      description: 'Opens the INDA Group contact form in this tab, in the language of the current page, so the person can review and send a request. Does not send anything.',
      inputSchema: { type: 'object', properties: {} },
      execute: function () {
        var url = location.origin + prefix + '/contact/#book';
        setTimeout(function () { location.href = url; }, 0);
        return Promise.resolve({ opened: url });
      }
    }
  ];
  tools.forEach(function (t) {
    try { Promise.resolve(mc.registerTool(t, { signal: ctl.signal })).catch(function () {}); } catch (e) {}
  });
  addEventListener('pagehide', function () { ctl.abort(); });
})();
