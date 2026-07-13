import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { describe, it } from 'node:test';

const html = readFileSync(new URL('../index.html', import.meta.url), 'utf8');

describe('direct HTML Mini App', () => {
  it('ships the app as a directly usable HTML document', () => {
    assert.match(html, /<style>/);
    assert.match(html, /<script>/);
    assert.match(html, /可直接使用的 HTML 版本/);
  });

  it('includes the requested Mini App functions', () => {
    assert.match(html, /Telegram 狀態/);
    assert.match(html, /API 健康檢查/);
    assert.match(html, /需求草稿/);
    assert.match(html, /事件紀錄/);
    assert.match(html, /function checkHealth/);
    assert.match(html, /function saveDraft/);
    assert.match(html, /function exportDiagnostics/);
  });
});
