/**
 * SkyLink API — Real-Time Flight Tracking (Node.js)
 * Tracks live aircraft over a location using ADS-B data.
 *
 * Usage:
 *   node track_aircraft.js --key YOUR_KEY --lat 51.5 --lon -0.12 --radius 80
 *   node track_aircraft.js --key YOUR_KEY --airline "British Airways"
 *   node track_aircraft.js --key YOUR_KEY --bbox "51.0,-1.0,52.5,1.5"
 *
 * Get your free API key: https://rapidapi.com/skylink-api-skylink-api-default/api/skylink-api
 */

const axios = require('axios');

const API_HOST = 'skylink-api.p.rapidapi.com';
const BASE_URL = `https://${API_HOST}/v3/adsb/aircraft`;

function getHeaders(apiKey) {
  return {
    'x-rapidapi-key': apiKey,
    'x-rapidapi-host': API_HOST,
  };
}

async function trackByLocation(apiKey, lat, lon, radius = 100) {
  const { data } = await axios.get(BASE_URL, {
    headers: getHeaders(apiKey),
    params: { lat, lon, radius },
  });

  console.log(`\nTracking ${data.total_count} aircraft within ${radius}km of (${lat}, ${lon})`);
  data.aircraft.slice(0, 15).forEach(ac => {
    console.log(
      `  ${(ac.callsign || 'N/A').padEnd(10)} ` +
      `${(ac.aircraft_type || '?').padEnd(8)} ` +
      `Alt: ${ac.altitude || '?'}ft  ` +
      `${ac.ground_speed || '?'}kt  ` +
      `${ac.operator || ''}`
    );
  });
}

async function trackByAirline(apiKey, airline) {
  const { data } = await axios.get(BASE_URL, {
    headers: getHeaders(apiKey),
    params: { airline },
  });

  console.log(`\nTracking ${data.total_count} ${airline} aircraft`);
  data.aircraft.slice(0, 15).forEach(ac => {
    console.log(
      `  ${(ac.callsign || 'N/A').padEnd(10)} ` +
      `${(ac.registration || 'N/A').padEnd(10)} ` +
      `${ac.aircraft_type || '?'}  ` +
      `Alt: ${ac.altitude || '?'}ft`
    );
  });
}

async function trackByBbox(apiKey, bbox) {
  const { data } = await axios.get(BASE_URL, {
    headers: getHeaders(apiKey),
    params: { bbox },
  });

  console.log(`\nTracking ${data.total_count} aircraft in bbox ${bbox}`);
  data.aircraft.slice(0, 15).forEach(ac => {
    console.log(
      `  ${(ac.callsign || 'N/A').padEnd(10)} ` +
      `Alt: ${ac.altitude || '?'}ft  ` +
      `(${(ac.latitude || 0).toFixed(2)}, ${(ac.longitude || 0).toFixed(2)})`
    );
  });
}

// Parse simple CLI args
const args = process.argv.slice(2);
const get = (flag) => {
  const idx = args.indexOf(flag);
  return idx !== -1 ? args[idx + 1] : null;
};

const key = get('--key');
if (!key) {
  console.error('Usage: node track_aircraft.js --key YOUR_KEY [--lat N --lon N] [--airline NAME] [--bbox BBOX]');
  process.exit(1);
}

const airline = get('--airline');
const bbox = get('--bbox');
const lat = get('--lat');
const lon = get('--lon');
const radius = get('--radius') || 100;

(async () => {
  try {
    if (airline) {
      await trackByAirline(key, airline);
    } else if (bbox) {
      await trackByBbox(key, bbox);
    } else if (lat && lon) {
      await trackByLocation(key, parseFloat(lat), parseFloat(lon), parseInt(radius));
    } else {
      console.log('No search mode specified. Defaulting to London area...');
      await trackByBbox(key, '51.0,-1.0,52.5,1.5');
    }
  } catch (err) {
    console.error('Error:', err.response?.data || err.message);
  }
})();
