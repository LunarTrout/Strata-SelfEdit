import io

NL = chr(10)
body = ('Ранний вывод «захват не пишет input-строки ⇒ офлайн-fit закрыт» ЛОЖЕН: в capture каталоге есть `<site>.input.u16` '
        '(run b6e988e56031439dbf22922f169d9312, слои L1/L4/L5/L13/L23, 8192 байт). Требуется полный относительный путь '
        'ending in `.before.f32`; input_format fp16/bf16 читает `.input.u16`. Проверка: analyze_projection_weights('
        'blk.23.attn_output.weight, [base.L23.before.f32], fp16) -> observed_input_rank 1, singular gain 0.4392169117927551, '
        'relative_reconstruction_error 0.0007335728732869029, quant Q5_K.')
add = NL + NL + '## Урок 130. Input-строки захвачены; fit-путь открыт при правильном имени снимка' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')