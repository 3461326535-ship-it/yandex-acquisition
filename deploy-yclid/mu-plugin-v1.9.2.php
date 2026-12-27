<?php
/**
 * Plugin Name:  Lisun GCLID Preserver
 * Description:  Map first-touch and last-click GCLID/GBRAID/WBRAID from the current WPForms User Journey submission.
 * Version:      1.9.2
 * Author:       Lisun Group
 */

defined( 'ABSPATH' ) || exit;

// ---------------------------------------------------------------------------
// WPFORMS USER JOURNEY PATCH CONFIG
// ---------------------------------------------------------------------------
add_filter(
	'wpforms_user_journey_loader_max_head_items',
	static function () {
		return 10;
	}
);

add_filter(
	'wpforms_user_journey_process_allowed_hosts',
	static function ( $hosts ) {
		$hosts[] = 'demo.lisungroup.com';
		$hosts[] = 'es.lisungroup.com';
		$hosts[] = 'de.lisungroup.com';

		return array_values( array_unique( $hosts ) );
	}
);

// ---------------------------------------------------------------------------
// DIAGNOSTIC LOGGER
// ---------------------------------------------------------------------------
function lisun_diag_log( string $msg ): void {
	$file = WP_CONTENT_DIR . '/lisun-gclid-diagnostic.log';
	$line = '[' . gmdate( 'Y-m-d H:i:s' ) . ' UTC] ' . $msg . PHP_EOL;
	error_log( $line, 3, $file );
}

function lisun_parse_click_ids_from_url(
	string $url,
	array &$first,
	array &$last,
	array &$first_source_url,
	array &$last_source_url
): void {
	$query = wp_parse_url( $url, PHP_URL_QUERY );

	if ( empty( $query ) ) {
		return;
	}

	parse_str( $query, $params );

	foreach ( [ 'gclid', 'gbraid', 'wbraid', 'yclid' ] as $key ) {
		if ( ! empty( $params[ $key ] ) ) {
			$value = is_scalar( $params[ $key ] ) ? (string) $params[ $key ] : '';

			if ( $value === '' ) {
				continue;
			}

			$value = sanitize_text_field( wp_unslash( $value ) );

			// First occurrence wins for first-touch.
			if ( empty( $first[ $key ] ) ) {
				$first[ $key ] = $value;
				$first_source_url[ $key ] = esc_url_raw( $url );
			}

			// Last occurrence wins for last-click.
			$last[ $key ]            = $value;
			$last_source_url[ $key ] = esc_url_raw( $url );
		}
	}
}

function lisun_get_click_ids_from_submission(): array {
	$first            = [ 'gclid' => '', 'gbraid' => '', 'wbraid' => '', 'yclid' => '' ];
	$last             = [ 'gclid' => '', 'gbraid' => '', 'wbraid' => '', 'yclid' => '' ];
	$first_source_url = [ 'gclid' => '', 'gbraid' => '', 'wbraid' => '', 'yclid' => '' ];
	$last_source_url  = [ 'gclid' => '', 'gbraid' => '', 'wbraid' => '', 'yclid' => '' ];

	if ( ! empty( $_POST['_wpfuj'] ) ) {
		$journey_data = json_decode( wp_unslash( $_POST['_wpfuj'] ), true );

		if ( is_array( $journey_data ) ) {
			ksort( $journey_data );

			foreach ( $journey_data as $record ) {
				$record = urldecode( (string) $record );
				$parts  = explode( '|#|', $record, 2 );
				$url    = $parts[0] ?? '';

				if ( ! empty( $url ) ) {
					lisun_parse_click_ids_from_url( $url, $first, $last, $first_source_url, $last_source_url );
				}
			}
		}
	}

	return [
		'first'            => $first,
		'last'             => $last,
		'first_source_url' => $first_source_url,
		'last_source_url'  => $last_source_url,
	];
}

function lisun_field_key_from_label( array $field ): string {
	$candidates = [
		$field['label'] ?? '',
		$field['admin_label'] ?? '',
		$field['name'] ?? '',
	];

	foreach ( $candidates as $candidate ) {
		$normalized = strtolower( preg_replace( '/[^a-z0-9]/i', '', (string) $candidate ) );

		if ( in_array( $normalized, [ 'gclid', 'gbraid', 'wbraid', 'yclid' ], true ) ) {
			return $normalized;
		}
	}

	return '';
}

add_filter( 'wpforms_process_filter', 'lisun_populate_click_id_hidden_fields', 20, 3 );

function lisun_populate_click_id_hidden_fields( $fields, $entry, $form_data ) {
	$submission = lisun_get_click_ids_from_submission();
	$found      = $submission['last'];
	$filled     = [];

	if ( empty( $form_data['fields'] ) || ! is_array( $form_data['fields'] ) ) {
		return $fields;
	}

	foreach ( $form_data['fields'] as $field_id => $field ) {
		if ( ! is_array( $field ) ) {
			continue;
		}

		$key = lisun_field_key_from_label( $field );

		if ( $key === '' || empty( $found[ $key ] ) ) {
			continue;
		}

		if ( isset( $fields[ $field_id ] ) && is_array( $fields[ $field_id ] ) ) {
			$fields[ $field_id ]['value']     = $found[ $key ];
			$fields[ $field_id ]['value_raw'] = $found[ $key ];
		}

		if ( isset( $_POST['wpforms']['fields'] ) && is_array( $_POST['wpforms']['fields'] ) ) {
			$_POST['wpforms']['fields'][ $field_id ] = $found[ $key ];
		}

		$filled[] = strtoupper( $key ) . '#field_' . $field_id;
	}

	if ( ! empty( $filled ) ) {
		lisun_diag_log( 'PROCESS_FILTER_FILLED=' . implode( ',', $filled ) );
	}

	return $fields;
}

// ---------------------------------------------------------------------------
// SERVER-SIDE: Extract + Save + DIAGNOSE
// ---------------------------------------------------------------------------
add_action( 'wpforms_process_entry_saved', 'lisun_save_gclid_entry_meta', 20, 4 );

function lisun_save_gclid_entry_meta( $fields, $entry, $form_data, $entry_id ): void {

	$diag_parts = [];
	$diag_parts[] = 'Entry=' . $entry_id;

	// ---- Layer 5a: Raw POST data ----
	$post_raw = [
		'_wpfuj' => empty( $_POST['_wpfuj'] ) ? 'EMPTY' : 'PRESENT',
	];
	$diag_parts[] = 'POST=' . wp_json_encode( $post_raw );

	// ---- Layer 3: User Journey rows ----
	$journey_rows = [];
	if ( function_exists( 'wpforms_user_journey' ) && wpforms_user_journey() ) {
		$journey_rows = wpforms_user_journey()->db->get_rows( [ 'entry_id' => $entry_id ] );
	}

	$journey_summary      = [];
	$found_in_journey     = [ 'gclid' => '', 'gbraid' => '', 'wbraid' => '', 'yclid' => '' ];
	$latest_in_journey    = [ 'gclid' => '', 'gbraid' => '', 'wbraid' => '', 'yclid' => '' ];

	if ( ! empty( $journey_rows ) ) {
		foreach ( $journey_rows as $idx => $row ) {
			$row_params = [];
			if ( ! empty( $row->parameters ) ) {
				$p = json_decode( $row->parameters, true );
				if ( is_array( $p ) ) {
					foreach ( [ 'gclid', 'gbraid', 'wbraid', 'yclid' ] as $k ) {
						if ( ! empty( $p[ $k ] ) ) {
							$value            = sanitize_text_field( $p[ $k ] );
							$row_params[ $k ] = substr( $value, 0, 20 );
							if ( empty( $found_in_journey[ $k ] ) ) {
								$found_in_journey[ $k ] = $value;
							}
							$latest_in_journey[ $k ] = $value;
						}
					}
				}
			}
			$journey_summary[] = 'row' . $idx . '=' . wp_json_encode( $row_params );
		}
	}
	$diag_parts[] = 'JOURNEY_ROWS=' . count( $journey_rows ) . '|' . implode( ';', $journey_summary );

	// ---- Layer 5c: Final extraction ----
	$submission = lisun_get_click_ids_from_submission();
	$first      = $submission['first'];
	$last       = $submission['last'];
	$first_urls = $submission['first_source_url'];
	$last_urls  = $submission['last_source_url'];

	foreach ( [ 'gclid', 'gbraid', 'wbraid', 'yclid' ] as $key ) {
		// The POST User Journey is authoritative for the field and is available
		// before WPForms saves the entry. DB rows are only a later cross-check.
		if ( empty( $first[ $key ] ) && ! empty( $found_in_journey[ $key ] ) ) {
			$first[ $key ] = $found_in_journey[ $key ];
		}
		if ( empty( $last[ $key ] ) && ! empty( $latest_in_journey[ $key ] ) ) {
			$last[ $key ] = $latest_in_journey[ $key ];
		}
	}

	$diag_parts[] = 'EXTRACTED=' . wp_json_encode( [
		'first' => [
			'gclid'  => $first['gclid']  ? 'YES' : 'NO',
			'gbraid' => $first['gbraid'] ? 'YES' : 'NO',
			'wbraid' => $first['wbraid'] ? 'YES' : 'NO',
		],
		'last' => [
			'gclid'  => $last['gclid']  ? 'YES' : 'NO',
			'gbraid' => $last['gbraid'] ? 'YES' : 'NO',
			'wbraid' => $last['wbraid'] ? 'YES' : 'NO',
		],
	] );

	// ---- Write meta ----
	$entry_meta = wpforms()->obj( 'entry_meta' );
	$saved_meta = [];

	if ( $entry_meta ) {
		$values_to_save = [];

		// The single existing GCLID/GBRAID/WBRAID field and legacy metadata
		// represent last-click. The explicit FIRST_* values retain first-touch.
		foreach ( $last as $key => $value ) {
			if ( $value !== '' ) {
				$values_to_save[ strtoupper( $key ) ] = [ $value, $last_urls[ $key ] ?? '' ];
			}
		}
		foreach ( $first as $key => $value ) {
			if ( $value !== '' ) {
				$values_to_save[ 'FIRST_' . strtoupper( $key ) ] = [ $value, $first_urls[ $key ] ?? '' ];
			}
		}
		foreach ( $last as $key => $value ) {
			if ( $value !== '' ) {
				$values_to_save[ 'LAST_' . strtoupper( $key ) ] = [ $value, $last_urls[ $key ] ?? '' ];
			}
		}

		foreach ( $values_to_save as $label => $meta_value ) {
			$value     = $meta_value[0];
			$meta_url  = $meta_value[1];
			if ( $value === '' ) continue;

			$existing = $entry_meta->get_meta( [
				'entry_id' => absint( $entry_id ),
				'type'     => 'log',
				'number'   => 100,
			] );

			$dup   = false;

			if ( ! empty( $existing ) ) {
				foreach ( $existing as $row ) {
					$decoded = json_decode( $row->data, true );
					if ( is_array( $decoded ) && isset( $decoded['label'] ) && $decoded['label'] === $label ) {
						$dup = true;
						break;
					}
				}
			}

			if ( $dup ) continue;

			$meta_data = [ 'label' => $label, 'value' => $value ];
			if ( $meta_url !== '' ) $meta_data['url'] = $meta_url;

			$entry_meta->add( [
				'entry_id' => absint( $entry_id ),
				'form_id'  => absint( $form_data['id'] ),
				'user_id'  => get_current_user_id(),
				'type'     => 'log',
				'data'     => wp_json_encode( $meta_data ),
			] );

			$saved_meta[] = $label;
		}
	}

	$diag_parts[] = 'SAVED_META=' . ( empty( $saved_meta ) ? 'NONE' : implode( ',', $saved_meta ) );

	// ---- Final log line ----
	lisun_diag_log( implode( ' | ', $diag_parts ) );
}
