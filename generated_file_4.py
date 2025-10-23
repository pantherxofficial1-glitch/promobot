<?php
function isAdmin($user_id) {
    return $user_id == OWNER_ID;
}

function handleAdminCommand($chat_id, $text, $telegram, $log) {
    $parts = explode(' ', $text);
    $command = strtolower($parts[0]);
    
    switch ($command) {
        case '/editlogo':
            if (isset($parts[1])) {
                $settings = json_decode(file_get_contents(DATA_PATH . 'settings.json'), true);
                $settings['logo'] = $parts[1];
                file_put_contents(DATA_PATH . 'settings.json', json_encode($settings, JSON_PRETTY_PRINT));
                
                $telegram->sendMessage([
                    'chat_id' => $chat_id,
                    'text' => "✅ Logo updated successfully!"
                ]);
            } else {
                $telegram->sendMessage([
                    'chat_id' => $chat_id,
                    'text' => "❌ Usage: /editlogo [url]"
                ]);
            }
            break;
            
        case '/editcaption':
            if (isset($parts[1])) {
                $settings = json_decode(file_get_contents(DATA_PATH . 'settings.json'), true);
                $settings['caption'] = implode(' ', array_slice($parts, 1));
                file_put_contents(DATA_PATH . 'settings.json', json_encode($settings, JSON_PRETTY_PRINT));
                
                $telegram->sendMessage([
                    'chat_id' => $chat_id,
                    'text' => "✅ Caption updated successfully!"
                ]);
            } else {
                $telegram->sendMessage([
                    'chat_id' => $chat_id,
                    'text' => "❌ Usage: /editcaption [text]"
                ]);
            }
            break;
            
        case '/editlink':
            if (isset($parts[1]) && isset($parts[2]) && is_numeric($parts[1]) && $parts[1] >= 1 && $parts[1] <= 10) {
                $settings = json_decode(file_get_contents(DATA_PATH . 'settings.json'), true);
                $settings['links'][$parts[1] - 1] = $parts[2];
                file_put_contents(DATA_PATH . 'settings.json', json_encode($settings, JSON_PRETTY_PRINT));
                
                $telegram->sendMessage([
                    'chat_id' => $chat_id,
                    'text' => "✅ Link #{$parts[1]} updated successfully!"
                ]);
            } else {
                $telegram->sendMessage([
                    'chat_id' => $chat_id,
                    'text' => "❌ Usage: /editlink [1-10] [url]"
                ]);
            }
            break;
            
        case '/editbuttonname':
            if (isset($parts[1]) && isset($parts[2])) {
                $settings = json_decode(file_get_contents(DATA_PATH . 'settings.json'), true);
                
                if ($parts[1] == 'verify') {
                    $settings['verify_button'] = $parts[2];
                } elseif (is_numeric($parts[1]) && $parts[1] >= 1 && $parts[1] <= 8) {
                    $settings['button_names'][$parts[1] - 1] = $parts[2];
                } else {
                    $telegram->sendMessage([
                        'chat_id' => $chat_id,
                        'text' => "❌ Usage: /editbuttonname [1-8/verify] [name]"
                    ]);
                    return;
                }
                
                file_put_contents(DATA_PATH . 'settings.json', json_encode($settings, JSON_PRETTY_PRINT));
                $telegram->sendMessage([
                    'chat_id' => $chat_id,
                    'text' => "✅ Button name updated successfully!"
                ]);
            } else {
                $telegram->sendMessage([
                    'chat_id' => $chat_id,
                    'text' => "❌ Usage: /editbuttonname [1-8/verify] [name]"
                ]);
            }
            break;
            
        case '/editreferral':
            if (isset($parts[1]) && isset($parts[2]) && isset($parts[3])) {
                $settings = json_decode(file_get_contents(DATA_PATH . 'settings.json'), true);
                
                foreach ($settings['referral_tiers'] as $index => $tier) {
                    if ($tier['referrals'] == $parts[1]) {
                        $settings['referral_tiers'][$index]['name'] = $parts[2];
                        $settings['referral_tiers'][$index]['file'] = $parts[3];
                        
                        file_put_contents(DATA_PATH . 'settings.json', json_encode($settings, JSON_PRETTY_PRINT));
                        
                        $telegram->sendMessage([
                            'chat_id' => $chat_id,
                            'text' => "✅ Referral tier {$parts[1]} updated successfully!"
                        ]);
                        return;
                    }
                }
                
                $telegram->sendMessage([
                    'chat_id' => $chat_id,
                    'text' => "❌ Tier {$parts[1]} not found!"
                ]);
            } else {
                $telegram->sendMessage([
                    'chat_id' => $chat_id,
                    'text' => "❌ Usage: /editreferral [tier] [name] [file]"
                ]);
            }
            break;
            
        case '/makegiftcode':
            if (isset($parts[1]) && isset($parts[2]) && isset($parts[3]) && is_numeric($parts[2]) && is_numeric($parts[3])) {
                $giftcodes = json_decode(file_get_contents(DATA_PATH . 'giftcodes.json'), true);
                
                $giftcodes[$parts[1]] = [
                    'limit' => (int)$parts[2],
                    'coins' => (int)$parts[3],
                    'used' => 0
                ];
                
                file_put_contents(DATA_PATH . 'giftcodes.json', json_encode($giftcodes, JSON_PRETTY_PRINT));
                
                $telegram->sendMessage([
                    'chat_id' => $chat_id,
                    'text' => "✅ Gift code created successfully!\nCode: {$parts[1]}\nLimit: {$parts[2]}\nCoins: {$parts[3]}"
                ]);
            } else {
                $telegram->sendMessage([
                    'chat_id' => $chat_id,
                    'text' => "❌ Usage: /makegiftcode [code] [limit] [coins]"
                ]);
            }
            break;
            
        case '/startgiveaway':
            if (isset($parts[1]) && isset($parts[2]) && is_numeric($parts[2])) {
                $giveaway = json_decode(file_get_contents(DATA_PATH . 'giveaway.json'), true);
                
                $giveaway['active'] = true;
                $giveaway['prize'] = $parts[1];
                $giveaway['end_time'] = time() + ($parts[2] * 3600);
                $giveaway['participants'] = [];
                
                file_put_contents(DATA_PATH . 'giveaway.json', json_encode($giveaway, JSON_PRETTY_PRINT));
                
                $telegram->sendMessage([
                    'chat_id' => $chat_id,
                    'text' => "✅ Giveaway started successfully!\nPrize: {$parts[1]}\nDuration: {$parts[2]} hours"
                ]);
            } else {
                $telegram->sendMessage([
                    'chat_id' => $chat_id,
                    'text' => "❌ Usage: /startgiveaway [prize] [hours]"
                ]);
            }
            break;
            
        case '/endgiveaway':
            $giveaway = json_decode(file_get_contents(DATA_PATH . 'giveaway.json'), true);
            
            if ($giveaway['active']) {
                $giveaway['active'] = false;
                file_put_contents(DATA_PATH . 'giveaway.json', json_encode($giveaway, JSON_PRETTY_PRINT));
                
                // Select winner
                if (!empty($giveaway['participants'])) {
                    $winner = $giveaway['participants'][array_rand($giveaway['participants'])];
                    
                    $telegram->sendMessage([
                        'chat_id' => $chat_id,
                        'text' => "🎉 Giveaway ended!\nWinner: $winner"
                    ]);
                    
                    // Notify winner
                    $telegram->sendMessage([
                        'chat_id' => $winner,
                        'text' => "🎊 Congratulations! You won the giveaway!\nPrize: {$giveaway['prize']}"
                    ]);
                } else {
                    $telegram->sendMessage([
                        'chat_id' => $chat_id,
                        'text' => "❌ No participants in the giveaway!"
                    ]);
                }
            } else {
                $telegram->sendMessage([
                    'chat_id' => $chat_id,
                    'text' => "❌ No active giveaway!"
                ]);
            }
            break;
            
        case '/broadcast':
            if (isset($parts[1])) {
                $message = implode(' ', array_slice($parts, 1));
                $users = json_decode(file_get_contents(DATA_PATH . 'users.json'), true);
                
                $success = 0;
                $failed = 0;
                
                foreach ($users as $user_id => $user) {
                    try {
                        $telegram->sendMessage([
                            'chat_id' => $user['chat_id'],
                            'text' => $message,
                            'parse_mode' => 'HTML'
                        ]);
                        $success++;
                    } catch (Exception $e) {
                        $failed++;
                        $log->error("Broadcast failed to $user_id: " . $e->getMessage());
                    }
                }
                
                $telegram->sendMessage([
                    'chat_id' => $chat_id,
                    'text' => "✅ Broadcast completed!\nSuccess: $success\nFailed: $failed"
                ]);
            } else {
                $telegram->sendMessage([
                    'chat_id' => $chat_id,
                    'text' => "❌ Usage: /broadcast [message]"
                ]);
            }
            break;
            
        case '/notification':
            if (isset($parts[1])) {
                $message = implode(' ', array_slice($parts, 1));
                $notifications = json_decode(file_get_contents(DATA_PATH . 'notifications.json'), true);
                
                $notifications[] = [
                    'message' => $message,
                    'timestamp' => date('Y-m-d H:i:s')
                ];
                
                file_put_contents(DATA_PATH . 'notifications.json', json_encode($notifications, JSON_PRETTY_PRINT));
                
                $telegram->sendMessage([
                    'chat_id' => $chat_id,
                    'text' => "✅ Notification saved successfully!"
                ]);
            } else {
                $telegram->sendMessage([
                    'chat_id' => $chat_id,
                    'text' => "❌ Usage: /notification [message]"
                ]);
            }
            break;
            
        case '/maintenance':
            if (isset($parts[1]) && in_array(strtolower($parts[1]), ['on', 'off'])) {
                $settings = json_decode(file_get_contents(DATA_PATH . 'settings.json'), true);
                $settings['maintenance'] = strtolower($parts[1]) == 'on';
                file_put_contents(DATA_PATH . 'settings.json', json_encode($settings, JSON_PRETTY_PRINT));
                
                $status = $settings['maintenance'] ? 'enabled' : 'disabled';
                $telegram->sendMessage([
                    'chat_id' => $chat_id,
                    'text' => "✅ Maintenance mode $status!"
                ]);
                
                // Notify all users
                if ($settings['maintenance']) {
                    $users = json_decode(file_get_contents(DATA_PATH . 'users.json'), true);
                    foreach ($users as $user) {
                        $telegram->sendMessage([
                            'chat_id' => $user['chat_id'],
                            'text' => "⚠️ Maintenance mode is now active. The bot may be temporarily unavailable."
                        ]);
                    }
                }
            } else {
                $telegram->sendMessage([
                    'chat_id' => $chat_id,
                    'text' => "❌ Usage: /maintenance on/off"
                ]);
            }
            break;
            
        case '/resetuser':
            if (isset($parts[1]) && is_numeric($parts[1])) {
                $user_id = (int)$parts[1];
                $users = json_decode(file_get_contents(DATA_PATH . 'users.json'), true);
                
                if (isset($users[$user_id])) {
                    $users[$user_id] = [
                        'chat_id' => $users[$user_id]['chat_id'],
                        'verified' => false,
                        'coins' => 0,
                        'referrals' => 0,
                        'referred_by' => null,
                        'files_access' => [],
                        'joined_at' => $users[$user_id]['joined_at']
                    ];
                    
                    file_put_contents(DATA_PATH . 'users.json', json_encode($users, JSON_PRETTY_PRINT));
                    
                    $coins = json_decode(file_get_contents(DATA_PATH . 'coins.json'), true);
                    $coins[$user_id] = 0;
                    file_put_contents(DATA_PATH . 'coins.json', json_encode($coins, JSON_PRETTY_PRINT));
                    
                    $telegram->sendMessage([
                        'chat_id' => $chat_id,
                        'text' => "✅ User $user_id has been reset successfully!"
                    ]);
                } else {
                    $telegram->sendMessage([
                        'chat_id' => $chat_id,
                        'text' => "❌ User $user_id not found!"
                    ]);
                }
            } else {
                $telegram->sendMessage([
                    'chat_id' => $chat_id,
                    'text' => "❌ Usage: /resetuser [user_id]"
                ]);
            }
            break;
            
        default:
            $telegram->sendMessage([
                'chat_id' => $chat_id,
                'text' => "❌ Unknown admin command!"
            ]);
            break;
    }
}
?>