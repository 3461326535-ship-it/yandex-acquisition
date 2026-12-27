"""生成 v1.9.2：在 mu-plugin 里给点击 ID 键名列表加上 yclid。"""
import re

src = r'D:\20261126-cis-ads\deploy-yclid\mu-plugin-v1.9.1.php'
dst = r'D:\20261126-cis-ads\deploy-yclid\mu-plugin-v1.9.2.php'

text = open(src, encoding='utf-8').read()

list_old = "'gclid', 'gbraid', 'wbraid'"
list_new = "'gclid', 'gbraid', 'wbraid', 'yclid'"
init_old = "'gclid' => '', 'gbraid' => '', 'wbraid' => ''"
init_new = "'gclid' => '', 'gbraid' => '', 'wbraid' => '', 'yclid' => ''"

counts = (text.count(list_old), text.count(init_old))
text = text.replace(list_old, list_new).replace(init_old, init_new)
text = text.replace('Version:      1.9.1', 'Version:      1.9.2')
text = text.replace(
    ' * Map first-touch and last-click GCLID/GBRAID/WBRAID from the current WPForms User Journey submission.',
    ' * Map first-touch and last-click GCLID/GBRAID/WBRAID/YCLID from the current WPForms User Journey submission.'
)

open(dst, 'w', encoding='utf-8', newline='\n').write(text)
print('replaced lists=%d inits=%d' % counts)
print('yclid occurrences:', text.count('yclid'))
