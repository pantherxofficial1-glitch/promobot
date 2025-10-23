<?php
function addCoins($user_id, $amount) {
    $coins = json_decode(file_get_contents(DATA_PATH . 'coins.json'), true);
    
    if (!isset($coins[$user_id])) {
        $coins[$user_id] = 0;
    }
    
    $coins[$user_id] += $amount;
    file_put_contents(DATA_PATH . 'coins.json', json_encode($coins, JSON_PRETTY_PRINT));
    
    // Update user's coins in users.json
    $users = json_decode(file_get_contents(DATA_PATH . 'users.json'), true);
    $users[$user_id]['coins'] = $coins[$user_id];
    file_put_contents(DATA_PATH . 'users.json', json_encode($users, JSON_PRETTY_PRINT));
}

function getCoinsBalance($user_id) {
    $coins = json_decode(file_get_contents(DATA_PATH . 'coins.json'), true);
    return isset($coins[$user_id]) ? $coins[$user_id] : 0;
}

function handleRedeemCommand($chat_id, $text, $telegram) {
    $parts = explode(' ', $text);
    $user_id = getUserIdFromChatId($chat_id);
    
    if (isset($parts[1])) {
        $code = $parts[1];
        $giftcodes = json_decode(file_get_contents(DATA_PATH . 'giftcodes.json'), true);
        
        if (isset($giftcodes[$code])) {
            if ($giftcodes[$code]['used'] < $giftcodes[$code]['limit']) {
                addCoins($user_id, $giftcodes[$code]['coins']);
                $giftcodes[$code]['used']++;
                file_put_contents(DATA_PATH . 'giftcodes.json', json_encode($giftcodes, JSON_PRETTY_PRINT));
                
                $response = "✅ **Gift Code Redeemed Successfully!**\n\n";
                $response .= "🎁 You received {$giftcodes[$code]['coins']} coins!\n";
                $response .= "💰 New balance: " . getCoinsBalance($user_id) . " coins";
                
                $telegram->sendMessage([
                    'chat_id' => $chat_id,
                    'text' => $response,
                    'parse_mode' => 'Markdown'
                ]);
            } else {
                $telegram->sendMessage([
                    'chat_id' => $chat_id,
                    'text' => "❌ This gift code has reached its usage limit!"
                ]);
            }
        } else {
            $telegram->sendMessage([
                'chat_id' => $chat_id,
                'text' => "❌ Invalid gift code!"
            ]);
        }
    } else {
        $telegram->sendMessage([
            'chat_id' => $chat_id,
            'text' => "❌ Usage: /redeem [code]"
        ]);
    }
}
?>