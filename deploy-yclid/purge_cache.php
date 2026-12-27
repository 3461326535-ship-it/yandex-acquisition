<?php
// 清 WP Rocket 缓存（若配置了 Cloudflare 插件，会一并清 CF）
define( 'WP_USE_THEMES', false );
require '/www/wwwroot/lisungroup.com/wp-load.php';

if ( function_exists( 'rocket_clean_domain' ) ) {
    rocket_clean_domain();
    echo "rocket_clean_domain OK\n";
} else {
    echo "rocket_clean_domain missing\n";
}

$cf = get_option( 'wp_rocket_settings' );
echo 'cloudflare addon: ' . ( ! empty( $cf['cloudflare_api_key'] ) || ! empty( $cf['cloudflare_api_token'] ) ? 'configured' : 'not configured' ) . "\n";

if ( function_exists( 'rocket_clean_minify' ) ) {
    rocket_clean_minify();
}
if ( function_exists( 'rocket_clean_files' ) ) {
    rocket_clean_files( [ 'https://www.lisungroup.com/wp-content/themes/lisun/js/lisun-gclid-preserver.js' ] );
}
echo "done\n";
