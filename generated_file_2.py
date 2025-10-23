<?php
// Bot Configuration
define('BOT_TOKEN', '8139467550:AAFS87AgUnErLbtf15DJbIq9OYLcZQehV0c');
define('BOT_USERNAME', 'PANTHERMODSKEYROBOT');
define('OWNER_ID', 8442845664);
define('DEVELOPER', '@pantherxofficialreal');
define('VERSION', '12.0 ULTRA OFFICIAL');

// File Paths
define('DATA_PATH', __DIR__ . '/data/');
define('LOG_PATH', __DIR__ . '/logs/');

// Create directories if they don't exist
if (!file_exists(DATA_PATH)) mkdir(DATA_PATH, 0777, true);
if (!file_exists(LOG_PATH)) mkdir(LOG_PATH, 0777, true);

// Initialize uptime file
if (!file_exists(DATA_PATH . 'uptime.txt')) {
    file_put_contents(DATA_PATH . 'uptime.txt', time());
}
?>