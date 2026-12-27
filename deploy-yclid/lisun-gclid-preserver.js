( function () {
	'use strict';

	var STORAGE_NAME = '_wpfuj';
	var PRESERVE_KEY = '_lisun_gclid_preserved';
	var TTL_MS = 90 * 24 * 60 * 60 * 1000;
	var CLICK_KEYS = [ 'gclid', 'yclid' ];

	function canUseAttribution() {
		return !! ( window.LisunAttributionConsent && window.LisunAttributionConsent.marketingConsentGranted );
	}
	function readStorage( key ) { try { return window.localStorage.getItem( key ); } catch ( _ ) { return null; } }
	function writeStorage( key, value ) { try { window.localStorage.setItem( key, value ); return true; } catch ( _ ) { return false; } }
	function removeStorage( key ) { try { window.localStorage.removeItem( key ); } catch ( _ ) {} }

	function hasAnyClickId( value ) {
		return CLICK_KEYS.some( function ( key ) { return !! ( value && value[ key ] ); } );
	}

	function getPreserved() {
		var raw = readStorage( PRESERVE_KEY );
		if ( ! raw ) return null;
		try {
			var value = JSON.parse( raw );
			var savedAt = Number( value && value.savedAt );
			if ( ! value || ! hasAnyClickId( value ) || ! savedAt || Date.now() - savedAt > TTL_MS || savedAt > Date.now() + 60000 ) {
				removeStorage( PRESERVE_KEY );
				return null;
			}
			return value;
		} catch ( _ ) { removeStorage( PRESERVE_KEY ); return null; }
	}

	function savePreserved( ids, fullUrl, savedAt ) {
		if ( ! canUseAttribution() || ! hasAnyClickId( ids ) ) return;
		var timestamp = Number( savedAt ) || Date.now();
		var existing = getPreserved();
		if ( existing && Number( existing.savedAt ) > timestamp ) return;
		var stored = { fullUrl: fullUrl || window.location.href, savedAt: timestamp };
		CLICK_KEYS.forEach( function ( key ) { if ( ids[ key ] ) stored[ key ] = ids[ key ]; } );
		writeStorage( PRESERVE_KEY, JSON.stringify( stored ) );
	}

	function extractClickIds( url ) {
		var ids = {};
		try {
			var params = new URL( url, window.location.href ).searchParams;
			CLICK_KEYS.forEach( function ( key ) { ids[ key ] = params.get( key ); } );
		} catch ( _ ) {}
		return ids;
	}
	function dataHasClickId( data ) {
		return Object.keys( data || {} ).some( function ( key ) {
			if ( typeof data[ key ] !== 'string' ) return false;
			return CLICK_KEYS.some( function ( ck ) { return data[ key ].indexOf( ck + '=' ) !== -1; } );
		} );
	}

	function captureCurrentClickId() {
		var ids = extractClickIds( window.location.href );
		if ( hasAnyClickId( ids ) ) savePreserved( ids, window.location.href, Date.now() );
	}
	function scanWpfuj() {
		var raw = readStorage( STORAGE_NAME );
		if ( ! raw ) return;
		try {
			var data = JSON.parse( raw );
			if ( ! data || typeof data !== 'object' || Array.isArray( data ) ) return;
			Object.keys( data ).sort( function ( a, b ) { return Number( b ) - Number( a ); } ).some( function ( key ) {
				if ( typeof data[ key ] !== 'string' ) return false;
				var url = decodeURIComponent( data[ key ] ).split( '|#|' )[ 0 ] || '';
				var ids = extractClickIds( url );
				if ( ! hasAnyClickId( ids ) ) return false;
				savePreserved( ids, url, Number( key ) || Date.now() );
				return true;
			} );
		} catch ( _ ) {}
	}

	function ensureClickIdInForm( form ) {
		if ( ! canUseAttribution() ) return;
		var preserved = getPreserved();
		if ( ! preserved ) return;
		try {
			var input = form.querySelector( 'input[name="' + STORAGE_NAME + '"]' );
			var data = input && input.value ? JSON.parse( input.value ) : {};
			if ( ! data || typeof data !== 'object' || Array.isArray( data ) ) data = {};
			if ( Object.keys( data ).length === 0 ) {
				var stored = readStorage( STORAGE_NAME );
				data = stored ? JSON.parse( stored ) : {};
			}
			if ( dataHasClickId( data ) ) return;
			data[ String( preserved.savedAt ) ] = encodeURIComponent( preserved.fullUrl + '|#|' + document.title );
			if ( ! input ) {
				input = document.createElement( 'input' );
				input.type = 'hidden'; input.name = STORAGE_NAME; form.appendChild( input );
			}
			input.value = JSON.stringify( data );
			writeStorage( STORAGE_NAME, JSON.stringify( data ) );
		} catch ( _ ) {}
	}

	function initialise() { if ( canUseAttribution() ) { captureCurrentClickId(); scanWpfuj(); } }
	initialise();
	window.addEventListener( 'lisunMarketingConsentGranted', initialise );
	document.addEventListener( 'submit', function ( event ) {
		var form = event.target;
		if ( form && form.nodeName === 'FORM' && form.classList.contains( 'wpforms-form' ) ) ensureClickIdInForm( form );
	}, true );
} )();
