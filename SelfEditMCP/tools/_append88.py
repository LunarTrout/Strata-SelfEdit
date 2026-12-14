import io

NL = chr(10)
add = (NL + NL + '## Урок 88. Fit-путь структурно закрыт: input-снимки не записываются' + NL +
       'Все diagnostic-руны пишут только *.before.f32 / *.after.f32 (выход проекции); `fit_projection_adapter` требует `<site>.input.f32` и отклоняется ("No such artifact ... base.upstream.input.f32", перечисляя только before-файлы двух ранов). ' +
       '=> W\' = W + a bᵀ нельзя построить из горячих diagnostics без изменения конфигурации захвата (действие пользователя); альтернатива — output-side правки, которые preflight считает expansive.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')