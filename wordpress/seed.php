<?php
// Run with wp eval-file; this file is never a public endpoint.
if (!defined('WP_CLI') || !WP_CLI) { exit(1); }
$portfolio_url = rtrim(getenv('PORTFOLIO_URL') ?: '', '/');
$parts = wp_parse_url($portfolio_url);
if (!$parts || ($parts['scheme'] ?? '') !== 'https' || empty($parts['host']) || isset($parts['user']) || isset($parts['pass'])) {
    WP_CLI::error('URL HTTPS inválida: PORTFOLIO_URL');
}
$projects_url = $portfolio_url . '/projects.html#blog';
$pages = json_decode(file_get_contents(__DIR__ . '/content.json'), true, 512, JSON_THROW_ON_ERROR);
$author = get_user_by('login', getenv('WP_ADMIN_USER') ?: 'sebastian');
if (!$author) { WP_CLI::error('No se encontró al autor del blog'); }
wp_update_user(['ID' => $author->ID, 'display_name' => 'Sebastian Montemayor Trujillo']);
$ids = [];
foreach ($pages as $page) {
    $existing = get_page_by_path($page['slug'], OBJECT, 'page');
    if ($existing && $existing->post_status !== 'trash') {
        $ids[$page['slug']] = $existing->ID;
        continue;
    }
    $id = wp_insert_post([
        'post_name' => $page['slug'],
        'post_type' => 'page',
        'post_author' => $author->ID,
        'post_title' => $page['title'],
        'post_content' => $page['html'],
        'post_status' => 'publish',
        'comment_status' => 'closed',
        'ping_status' => 'closed',
    ], true);
    if (is_wp_error($id)) { WP_CLI::error($id->get_error_message()); }
    $ids[$page['slug']] = $id;
}
update_option('blogname', 'Notas de Sebastian');
update_option('blogdescription', '');
update_option('timezone_string', 'America/Monterrey');
update_option('show_on_front', 'page');
update_option('page_on_front', $ids['inicio']);
update_option('page_for_posts', $ids['blog']);
update_option('default_comment_status', 'closed');
update_option('default_ping_status', 'closed');
wp_update_term(1, 'category', ['name' => 'Proyectos', 'slug' => 'proyectos']);
$navigation = '';
foreach (['inicio' => 'Inicio', 'blog' => 'Blog'] as $slug => $label) {
    $attrs = ['label' => $label, 'type' => 'page', 'id' => $ids[$slug], 'url' => get_permalink($ids[$slug]), 'kind' => 'post-type'];
    $navigation .= '<!-- wp:navigation-link ' . wp_json_encode($attrs) . ' /-->';
}
$navigation .= '<!-- wp:navigation-link ' . wp_json_encode([
    'label' => 'Volver a proyectos', 'type' => 'custom', 'url' => $projects_url, 'kind' => 'custom',
]) . ' /-->';
$nav = get_page_by_path('navegacion-del-blog', OBJECT, 'wp_navigation');
$nav_id = wp_insert_post(['ID' => $nav ? $nav->ID : 0, 'post_name' => 'navegacion-del-blog',
    'post_type' => 'wp_navigation', 'post_status' => 'publish', 'post_title' => 'Navegación del blog', 'post_content' => $navigation]);
$header = '<!-- wp:group {"align":"wide","style":{"spacing":{"padding":{"top":"24px","bottom":"24px"}}},"layout":{"type":"flex","justifyContent":"space-between","flexWrap":"wrap"}} -->' .
    '<div class="wp-block-group alignwide" style="padding-top:24px;padding-bottom:24px"><!-- wp:site-title {"level":0} /-->' .
    '<!-- wp:navigation {"ref":' . $nav_id . ',"overlayMenu":"mobile"} /--></div><!-- /wp:group -->';
$footer = '<!-- wp:group {"align":"wide","style":{"spacing":{"padding":{"top":"48px","bottom":"32px"}}},"layout":{"type":"constrained"}} -->' .
    '<div class="wp-block-group alignwide" style="padding-top:48px;padding-bottom:32px"><!-- wp:site-title {"level":0} /-->' .
    '<!-- wp:paragraph --><p><a href="' . esc_url($portfolio_url) . '">Sitio personal de Sebastian</a> · ' .
    '<a href="' . esc_url($projects_url) . '">Volver a proyectos</a></p><!-- /wp:paragraph -->' .
    '<!-- wp:paragraph --><p><a href="' . esc_url($portfolio_url . '/privacidad.html') . '">Privacidad</a></p><!-- /wp:paragraph --></div><!-- /wp:group -->';
foreach (['header' => $header, 'footer' => $footer] as $slug => $content) {
    $existing = get_posts(['post_type' => 'wp_template_part', 'name' => $slug, 'numberposts' => 1,
        'tax_query' => [['taxonomy' => 'wp_theme', 'field' => 'slug', 'terms' => 'twentytwentyfive']]]);
    $id = wp_insert_post(['ID' => $existing ? $existing[0]->ID : 0, 'post_type' => 'wp_template_part',
        'post_status' => 'publish', 'post_name' => $slug, 'post_title' => $slug, 'post_content' => $content]);
    wp_set_object_terms($id, 'twentytwentyfive', 'wp_theme');
    wp_set_object_terms($id, $slug, 'wp_template_part_area');
}
// Local copies must never become indexable accidentally.
$host = wp_parse_url(home_url(), PHP_URL_HOST);
update_option('blog_public', in_array($host, ['localhost', '127.0.0.1'], true) ? 0 : 1);
WP_CLI::success('Estructura del blog preparada.');
