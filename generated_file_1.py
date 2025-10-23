<?php
require_once __DIR__ . '/vendor/autoload.php';
require_once __DIR__ . '/config.php';
require_once __DIR__ . '/error_handler.php';
require_once __DIR__ . '/admin.php';
require_once __DIR__ . '/referral.php';
require_once __DIR__ . '/earning.php';
require_once __DIR__ . '/giveaway.php';
require_once __DIR__ . '/notification.php';
require_once __DIR__ . '/support.php';

use Telegram\Bot\Api;
use Telegram\Bot\Keyboard\Keyboard;
use Monolog\Logger;
use Monolog\Handler\StreamHandler;

// Initialize logging
$log = new Logger('prime_mods_bot');
$log->pushHandler(new StreamHandler(__DIR__ . '/logs/bot.log', Logger::DEBUG));

// Initialize Telegram API
$telegram = new Api(BOT_TOKEN);

// Initialize data files
initializeDataFiles();

// Set webhook ( Uncomment when deployed )
// $telegram->setWebhook(['url' => 'https://yourdomain.com/index.php']);

try {
    // Get incoming update
    $update = $telegram->getWebhookUpdates();
    $message = $update->getMessage();
    $callback_query = $update->getCallbackQuery();
    
    // Handle callback queries
    if ($callback_query) {
        handleCallbackQuery($callback_query, $telegram, $log);
        exit;
    }
    
    // Handle messages
    if ($message) {
        $chat_id = $message->getChat()->getId();
        $text = trim($message->getText());
        $user_id = $message->getFrom()->getId();
        
        // Initialize user if new
        initializeUser($user_id, $chat_id);
        
        // Handle commands
        switch (strtolower($text)) {
            case '/start':
                sendWelcomeMessage($chat_id, $telegram);
                break;
            case '/verify':
                sendVerificationMessage($chat_id, $telegram);
                break;
            case '/coins':
                sendCoinsBalance($chat_id, $telegram);
                break;
            case '/referral':
                sendReferralInfo($chat_id, $telegram);
                break;
            case '/mystats':
                sendUserStats($chat_id, $telegram);
                break;
            case '/participate':
                participateGiveaway($chat_id, $telegram, $log);
                break;
            case '/files':
                sendAvailableFiles($chat_id, $telegram);
                break;
            case '/help':
                sendHelpMessage($chat_id, $telegram);
                break;
            default:
                // Handle redeem command
                if (strpos(strtolower($text), '/redeem') === 0) {
                    handleRedeemCommand($chat_id, $text, $telegram);
                }
                // Handle support command
                elseif (strpos(strtolower($text), '/support') === 0) {
                    handleSupportCommand($chat_id, $text, $telegram, $log);
                }
                // Handle admin commands
                elseif (isAdmin($user_id)) {
                    handleAdminCommand($chat_id, $text, $telegram, $log);
                }
                break;
        }
    }
} catch (Exception $e) {
    $log->error("Error: " . $e->getMessage());
}

function initializeDataFiles() {
    $files = [
        'users.json' => [],
        'referrals.json' => [],
        'coins.json' => [],
        'settings.json' => [
            'logo' => 'https://example.com/logo.jpg',
            'caption' => 'Welcome to PRIME MODS KEY GENERATOR BOT',
            'links' => array_fill(0, 10, 'https://t.me/example'),
            'button_names' => array_fill(0, 8, 'Join Channel'),
            'verify_button' => 'Verify All Channels',
            'referral_tiers' => [
                ['referrals' => 10, 'name' => 'Free Fire Access', 'file' => 'free_fire.zip'],
                ['referrals' => 15, 'name' => 'Senci Access', 'file' => 'senci.apk'],
                ['referrals' => 25, 'name' => 'Mods Access', 'file' => 'mods.zip'],
                ['referrals' => 30, 'name' => 'Head + Location Access', 'file' => 'head_location.zip'],
                ['referrals' => 35, 'name' => 'Paid Group Access', 'file' => 'paid_group.zip'],
                ['referrals' => 60, 'name' => 'All-in-One Combo', 'file' => 'all_in_one.zip']
            ],
            'maintenance' => false
        ],
        'giftcodes.json' => [],
        'uploads.json' => [],
        'giveaway.json' => ['active' => false, 'participants' => []],
        'notifications.json' => []
    ];
    
    foreach ($files as $file => $default) {
        if (!file_exists(__DIR__ . '/data/' . $file)) {
            file_put_contents(__DIR__ . '/data/' . $file, json_encode($default, JSON_PRETTY_PRINT));
        }
    }
}

function initializeUser($user_id, $chat_id) {
    $users = json_decode(file_get_contents(__DIR__ . '/data/users.json'), true);
    
    if (!isset($users[$user_id])) {
        $users[$user_id] = [
            'chat_id' => $chat_id,
            'verified' => false,
            'coins' => 0,
            'referrals' => 0,
            'referred_by' => null,
            'files_access' => [],
            'joined_at' => date('Y-m-d H:i:s')
        ];
        
        file_put_contents(__DIR__ . '/data/users.json', json_encode($users, JSON_PRETTY_PRINT));
        
        // Initialize coins
        $coins = json_decode(file_get_contents(__DIR__ . '/data/coins.json'), true);
        $coins[$user_id] = 0;
        file_put_contents(__DIR__ . '/data/coins.json', json_encode($coins, JSON_PRETTY_PRINT));
    }
}

function sendWelcomeMessage($chat_id, $telegram) {
    $settings = json_decode(file_get_contents(__DIR__ . '/data/settings.json'), true);
    $keyboard = Keyboard::make()
        ->inline()
        ->row(
            Keyboard::inlineButton(['text' => '🔑 Generate Key', 'callback_data' => 'generate_key']),
            Keyboard::inlineButton(['text' => '💰 Get Coins', 'callback_data' => 'get_coins'])
        )
        ->row(
            Keyboard::inlineButton(['text' => '📁 My Files', 'callback_data' => 'my_files']),
            Keyboard::inlineButton(['text' => '👥 Referral', 'callback_data' => 'referral_info'])
        )
        ->row(
            Keyboard::inlineButton(['text' => '🎁 Daily Gift', 'callback_data' => 'daily_gift']),
            Keyboard::inlineButton(['text' => '❓ Help', 'callback_data' => 'help'])
        );
    
    $response = "═══════════════════════╝\n";
    $response .= "🔥 PRIME MODS KEY GENERATOR 🔥\n";
    $response .= "═══════════════════════╝\n\n";
    $response .= "👋 Welcome to the Ultimate Key Generator!\n\n";
    $response .= "✨ Generate premium keys for exclusive mods\n";
    $response .= "💰 Earn coins through referrals\n";
    $response .= "🎁 Unlock daily rewards\n\n";
    $response .= "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n";
    $response .= "📌 To get started:\n";
    $response .= "1️⃣ Verify your account (/verify)\n";
    $response .= "2️⃣ Earn coins via referrals\n";
    $response .= "3️⃣ Redeem keys with your coins\n";
    $response .= "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n";
    $response .= "🔗 Developer: @pantherxofficialreal\n";
    $response .= "⚙️ Version: 12.0 ULTRA OFFICIAL\n";
    
    $telegram->sendPhoto([
        'chat_id' => $chat_id,
        'photo' => $settings['logo'],
        'caption' => $response,
        'reply_markup' => $keyboard
    ]);
}

function sendVerificationMessage($chat_id, $telegram) {
    $settings = json_decode(file_get_contents(__DIR__ . '/data/settings.json'), true);
    
    $keyboard = Keyboard::make()
        ->inline()
        ->row(Keyboard::inlineButton(['text' => $settings['verify_button'], 'callback_data' => 'verify_channels']));
    
    $response = "═══════════════════════╝\n";
    $response .= "🔐 ACCOUNT VERIFICATION 🔐\n";
    $response .= "═══════════════════════╝\n\n";
    $response .= "▰▱▱▱▱▱▱▱▱ 10%\n";
    $response .= "▰▰▰▱▱▱▱▱▱ 30%\n";
    $response .= "▰▰▰▰▰▰▰▱▱ 70%\n";
    $response .= "▰▰▰▰▰▰▰▰▰▰ 100%\n\n";
    $response .= "⏳ Verification in progress...\n\n";
    $response .= "👉 Complete verification to earn 3 coins!\n";
    $response .= "⏱️ You have 30 seconds to complete\n";
    $response .= "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n";
    $response .= "🔗 Join all required channels below:";
    
    $telegram->sendMessage([
        'chat_id' => $chat_id,
        'text' => $response,
        'reply_markup' => $keyboard
    ]);
}

function sendCoinsBalance($chat_id, $telegram) {
    $user_id = getUserIdFromChatId($chat_id);
    $coins = getCoinsBalance($user_id);
    
    $response = "═══════════════════════╝\n";
    $response .= "💰 YOUR COINS BALANCE 💰\n";
    $response .= "═══════════════════════╝\n\n";
    $response .= "╭─────────────────────────╮\n";
    $response .= "│         🪙 $coins coins        │\n";
    $response .= "╰─────────────────────────╯\n\n";
    $response .= "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n";
    $response .= "🔸 Ways to earn coins:\n";
    $response .= "• Verify account: +3 coins\n";
    $response .= "• Referral: +1 coin per user\n";
    $response .= "• Daily gift: Random coins\n";
    $response .= "• Gift codes: Custom amount\n";
    $response .= "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n";
    $response .= "💡 Tip: Use /referral to get your invite link!";
    
    $telegram->sendMessage([
        'chat_id' => $chat_id,
        'text' => $response,
        'parse_mode' => 'HTML'
    ]);
}

function sendReferralInfo($chat_id, $telegram) {
    $user_id = getUserIdFromChatId($chat_id);
    $referral_link = "https://t.me/" . BOT_USERNAME . "?start=$user_id";
    $referral_count = getReferralCount($user_id);
    
    $response = "═══════════════════════╝\n";
    $response .= "👥 REFERRAL SYSTEM 👥\n";
    $response .= "═══════════════════════╝\n\n";
    $response .= "🔗 Your Referral Link:\n";
    $response .= "<code>$referral_link</code>\n\n";
    $response .= "╭─────────────────────────╮\n";
    $response .= "│   👥 Referrals: $referral_count    │\n";
    $response .= "╰─────────────────────────╯\n\n";
    $response .= "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n";
    $response .= "🎁 REFERRAL REWARDS:\n";
    
    $tiers = json_decode(file_get_contents(__DIR__ . '/data/settings.json'), true)['referral_tiers'];
    foreach ($tiers as $tier) {
        $status = $referral_count >= $tier['referrals'] ? '✅' : '🔒';
        $response .= "$status {$tier['referrals']} Referrals → {$tier['name']}\n";
    }
    
    $response .= "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n";
    $response .= "💡 Share your link to earn rewards!";
    
    $telegram->sendMessage([
        'chat_id' => $chat_id,
        'text' => $response,
        'parse_mode' => 'HTML',
        'disable_web_page_preview' => true
    ]);
}

function sendUserStats($chat_id, $telegram) {
    $user_id = getUserIdFromChatId($chat_id);
    $users = json_decode(file_get_contents(__DIR__ . '/data/users.json'), true);
    $user = $users[$user_id];
    
    $uptime = 'N/A';
    if (file_exists(__DIR__ . '/data/uptime.txt')) {
        $start_time = file_get_contents(__DIR__ . '/data/uptime.txt');
        $uptime = formatTimeDifference(time() - $start_time);
    }
    
    $response = "═══════════════════════╝\n";
    $response .= "📊 YOUR ACCOUNT STATS 📊\n";
    $response .= "═══════════════════════╝\n\n";
    $response .= "╭─────────────────────────╮\n";
    $response .= "│ 👤 User ID: $user_id        │\n";
    $response .= "│ 💰 Coins: {$user['coins']}          │\n";
    $response .= "│ 👥 Referrals: {$user['referrals']}       │\n";
    $response .= "│ ✅ Verified: " . ($user['verified'] ? 'Yes' : 'No') . "         │\n";
    $response .= "╰─────────────────────────╯\n\n";
    $response .= "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n";
    $response .= "📅 Member Since: {$user['joined_at']}\n";
    $response .= "⏳ Bot Uptime: $uptime\n";
    $response .= "💾 Memory: " . formatBytes(memory_get_usage(true)) . "\n";
    $response .= "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n";
    $response .= "🔒 Files Unlocked: " . count($user['files_access']) . "\n";
    
    $telegram->sendMessage([
        'chat_id' => $chat_id,
        'text' => $response,
        'parse_mode' => 'HTML'
    ]);
}

function sendAvailableFiles($chat_id, $telegram) {
    $user_id = getUserIdFromChatId($chat_id);
    $users = json_decode(file_get_contents(__DIR__ . '/data/users.json'), true);
    $user = $users[$user_id];
    
    $response = "═══════════════════════╝\n";
    $response .= "📁 AVAILABLE FILES 📁\n";
    $response .= "═══════════════════════╝\n\n";
    
    if (empty($user['files_access'])) {
        $response .= "🔒 You haven't unlocked any files yet!\n\n";
        $response .= "💡 Earn coins through referrals to unlock files.";
    } else {
        $uploads = json_decode(file_get_contents(__DIR__ . '/data/uploads.json'), true);
        foreach ($user['files_access'] as $file_id) {
            if (isset($uploads[$file_id])) {
                $file = $uploads[$file_id];
                $response .= "🔑 {$file['name']}\n";
                $response .= "📅 Added: {$file['date']}\n";
                $response .= "⬇️ [Download File]({$file['url']})\n\n";
            }
        }
    }
    
    $response .= "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n";
    $response .= "💡 Use /redeem [code] to unlock more files!";
    
    $telegram->sendMessage([
        'chat_id' => $chat_id,
        'text' => $response,
        'parse_mode' => 'Markdown'
    ]);
}

function sendHelpMessage($chat_id, $telegram) {
    $response = "═══════════════════════╝\n";
    $response .= "❓ HELP CENTER ❓\n";
    $response .= "═══════════════════════╝\n\n";
    $response .= "🤖 **Available Commands:**\n\n";
    $response .= "🔹 /start - Show welcome message\n";
    $response .= "🔹 /verify - Verify your account\n";
    $response .= "🔹 /coins - Check your coin balance\n";
    $response .= "🔹 /referral - Get referral link\n";
    $response .= "🔹 /mystats - View your stats\n";
    $response .= "🔹 /redeem [code] - Redeem gift code\n";
    $response .= "🔹 /participate - Join giveaway\n";
    $response .= "🔹 /files - View unlocked files\n";
    $response .= "🔹 /support [message] - Contact support\n";
    $response .= "🔹 /help - Show this message\n\n";
    $response .= "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n";
    $response .= "💡 **How to earn coins:**\n";
    $response .= "1. Verify your account (+3 coins)\n";
    $response .= "2. Share your referral link (+1 per user)\n";
    $response .= "3. Redeem gift codes\n\n";
    $response .= "👑 **Developer:** @pantherxofficialreal\n";
    $response .= "⚙️ **Version:** 12.0 ULTRA OFFICIAL";
    
    $telegram->sendMessage([
        'chat_id' => $chat_id,
        'text' => $response,
        'parse_mode' => 'Markdown'
    ]);
}

function handleCallbackQuery($callback_query, $telegram, $log) {
    $callback_data = $callback_query->getData();
    $chat_id = $callback_query->getMessage()->getChat()->getId();
    $user_id = $callback_query->getFrom()->getId();
    
    // Handle callback actions
    switch ($callback_data) {
        case 'generate_key':
            $telegram->answerCallbackQuery([
                'callback_query_id' => $callback_query->getId(),
                'text' => 'Key generation coming soon!',
                'show_alert' => true
            ]);
            break;
            
        case 'get_coins':
            sendCoinsBalance($chat_id, $telegram);
            break;
            
        case 'my_files':
            sendAvailableFiles($chat_id, $telegram);
            break;
            
        case 'referral_info':
            sendReferralInfo($chat_id, $telegram);
            break;
            
        case 'daily_gift':
            handleDailyGift($chat_id, $telegram, $log);
            break;
            
        case 'help':
            sendHelpMessage($chat_id, $telegram);
            break;
            
        case 'verify_channels':
            handleVerification($callback_query, $telegram, $log);
            break;
            
        default:
            $telegram->answerCallbackQuery([
                'callback_query_id' => $callback_query->getId(),
                'text' => 'Unknown action',
                'show_alert' => true
            ]);
            break;
    }
}

function handleVerification($callback_query, $telegram, $log) {
    $chat_id = $callback_query->getMessage()->getChat()->getId();
    $user_id = $callback_query->getFrom()->getId();
    
    // Simulate verification process
    $telegram->answerCallbackQuery([
        'callback_query_id' => $callback_query->getId(),
        'text' => 'Verifying your account...'
    ]);
    
    // Simulate 30-second verification
    sleep(1); // In production, you'd implement actual verification
    
    $users = json_decode(file_get_contents(__DIR__ . '/data/users.json'), true);
    if (!$users[$user_id]['verified']) {
        $users[$user_id]['verified'] = true;
        addCoins($user_id, 3);
        file_put_contents(__DIR__ . '/data/users.json', json_encode($users, JSON_PRETTY_PRINT));
        
        $response = "✅ **Verification Successful!**\n\n";
        $response .= "🎉 You've earned 3 coins!\n";
        $response .= "💰 Current balance: " . getCoinsBalance($user_id) . " coins\n\n";
        $response .= "💡 Use /referral to get your invite link!";
        
        $telegram->sendMessage([
            'chat_id' => $chat_id,
            'text' => $response,
            'parse_mode' => 'Markdown'
        ]);
    } else {
        $telegram->sendMessage([
            'chat_id' => $chat_id,
            'text' => '✅ Your account is already verified!'
        ]);
    }
}

function handleDailyGift($chat_id, $telegram, $log) {
    $user_id = getUserIdFromChatId($chat_id);
    $gift_amount = rand(1, 5);
    
    addCoins($user_id, $gift_amount);
    
    $response = "╭─────────────────────────╮\n";
    $response .= "│        ✧ DAILY GIFT ✧        │\n";
    $response .= "╰─────────────────────────╯\n\n";
    $response .= "🎁 You received $gift_amount coins!\n\n";
    $response .= "💰 New balance: " . getCoinsBalance($user_id) . " coins\n";
    $response .= "⏰ Come back tomorrow for another gift!";
    
    $telegram->sendMessage([
        'chat_id' => $chat_id,
        'text' => $response,
        'parse_mode' => 'HTML'
    ]);
}

function getUserIdFromChatId($chat_id) {
    // In production, you'd have a proper mapping
    return $chat_id;
}

function formatTimeDifference($seconds) {
    $dt1 = new DateTime("@0");
    $dt2 = new DateTime("@$seconds");
    return $dt1->diff($dt2)->format('%a days, %h hours, %i minutes');
}

function formatBytes($bytes, $precision = 2) {
    $units = ['B', 'KB', 'MB', 'GB', 'TB'];
    $bytes = max($bytes, 0);
    $pow = floor(($bytes ? log($bytes) : 0) / log(1024));
    $pow = min($pow, count($units) - 1);
    $bytes /= pow(1024, $pow);
    return round($bytes, $precision) . ' ' . $units[$pow];
}
?>