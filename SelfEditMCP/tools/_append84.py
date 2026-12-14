import io

NL = chr(10)
add = (NL + NL + '## Урок 84. Probe-процессы не пишут лог при живом движке' + NL +
       '/health ok (loaded true, 00:45:19), но три diagnostic-запуска (bd5df0d0 pid 19088; dd4ce9aa/65567ec8 pids 10580/9568; 5cb861f3 pid 3684, слой [23]) дают done false, log_bytes 0, result.json отсутствует. ' +
       'Уменьшение объёма (40 слоёв -> 1) не помогло => fit-ready снимки недоступны без перезапуска; run_id сохранены для поздней проверки.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')