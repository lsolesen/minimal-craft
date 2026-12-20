---
layout: none
---
(function () {
  if (typeof lunr === 'undefined' || typeof store === 'undefined') return;

  var idx = lunr(function () {
    this.field('title');
    this.field('excerpt');
    this.field('categories');
    this.field('tags');
    this.ref('id');
    this.pipeline.remove(lunr.trimmer);

    for (var item in store) {
      this.add({
        title: store[item].title,
        excerpt: store[item].excerpt,
        categories: store[item].categories,
        tags: store[item].tags,
        id: item
      });
    }
  });

  function escapeHtml(str) {
    return String(str || '').replace(/[&<>"']/g, function (m) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[m];
    });
  }

  document.addEventListener('DOMContentLoaded', function () {
    var input = document.getElementById('search');
    var resultdiv = document.getElementById('results');
    if (!input || !resultdiv) return;

    input.addEventListener('input', function () {
      var query = input.value.trim().toLowerCase();
      if (!query) {
        resultdiv.innerHTML = '';
        return;
      }

      var results = idx.query(function (q) {
        query.split(lunr.tokenizer.separator).forEach(function (term) {
          if (!term) return;
          q.term(term, { boost: 100 });
          if (query.lastIndexOf(' ') !== query.length - 1) {
            q.term(term, { usePipeline: false, wildcard: lunr.Query.wildcard.TRAILING, boost: 10 });
          }
          q.term(term, { usePipeline: false, editDistance: 1, boost: 1 });
        });
      });

      var html = '<p class="results__found">' + results.length + ' {{ site.data.ui-text[site.locale].results_found | default: "Result(s) found" }}</p><div class="entries-list">';
      results.forEach(function (r) {
        var doc = store[r.ref];
        if (!doc) return;
        var snippet = (doc.excerpt || '').split(' ').slice(0, 24).join(' ');
        html += '<div class="list__item"><article class="archive__item">' +
          '<h2 class="archive__item-title"><a href="' + escapeHtml(doc.url) + '" rel="permalink">' + escapeHtml(doc.title) + '</a></h2>' +
          (snippet ? '<p class="archive__item-excerpt">' + escapeHtml(snippet) + '&hellip;</p>' : '') +
          '</article></div>';
      });
      html += '</div>';
      resultdiv.innerHTML = html;
    });
  });
})();
