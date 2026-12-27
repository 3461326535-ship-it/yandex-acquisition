<?php
// 只读验证：用真实部署的 mu-plugin 解析含 yclid 的 User Journey 数据。
define( 'WP_USE_THEMES', false );
require '/www/wwwroot/lisungroup.com/wp-load.php';

$url = 'https://ru.lisungroup.com/products/integrating-sphere/demo.html?etext=2202.abc&yclid=328482333297475583&gclid=TESTGCLID123';

$_POST['_wpfuj'] = wp_json_encode( [
    1700000000 => rawurlencode( $url . '|#|' . 'Тест' ),
] );

$result = lisun_get_click_ids_from_submission();

echo 'last yclid: ' . ( $result['last']['yclid'] ?? '(missing)' ) . PHP_EOL;
echo 'last gclid: ' . ( $result['last']['gclid'] ?? '(missing)' ) . PHP_EOL;
echo 'first yclid: ' . ( $result['first']['yclid'] ?? '(missing)' ) . PHP_EOL;
echo 'source url: ' . ( $result['last_source_url']['yclid'] ?? '(missing)' ) . PHP_EOL;

// 字段匹配：模拟一个 label 为 YCLID 的隐藏字段
$field = [ 'label' => 'YCLID', 'type' => 'hidden' ];
echo 'field key: ' . lisun_field_key_from_label( $field ) . PHP_EOL;
