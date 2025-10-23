<?php
function participateGiveaway($chat_id, $telegram, $log) {
    $user_id = getUserIdFromChatId($chat_id);
    $giveaway = json_decode(file_get_contents(DATA_PATH . 'giveaway.json'), true);
    
    if ($giveaway['active']) {
        if (!in_array($user_id, $giveaway['participants'])) {
            $giveaway['participants'][] = $user_id;
            file_put_contents(DATA_PATH . 'giveaway.json', json_encode($giveaway, JSON_PRETTY_PRINT));
            
            $response = "✅ **Successfully Joined Giveaway!**\n\n";
            $response .= "🎁 Prize: {$giveaway['prize']}\n";
            $response .= "⏰ Ends: " . date('Y-m-d H:i:s', $giveaway['end_time']) . "\n\n";
            $response .= "👥 Participants: " . count($giveaway['participants']) . "\n";
            $response .= "💡 Good luck!";
            
            $telegram->sendMessage([
                'chat_id' => $chat_id,
                'text' => $response,
                'parse_mode' => 'Markdown'
            ]);
        } else {
            $telegram->sendMessage([
                'chat_id' => $chat_id,
                'text' => "❌ You have already joined this giveaway!"
            ]);
        }
    } else {
        $telegram->sendMessage([
            'chat_id' => $chat_id,
            'text' => "❌ No active giveaway at the moment!"
        ]);
    }
}

function checkGiveawayStatus($telegram, $log) {
    $giveaway = json_decode(file_get_contents(DATA_PATH . 'giveaway.json'), true);
    
    if ($giveaway['active'] && time() > $giveaway['end_time']) {
        $giveaway['active'] = false;
        file_put_contents(DATA_PATH . 'giveaway.json', json_encode($giveaway, JSON_PRETTY_PRINT));
        
        // Select winner
        if (!empty($giveaway['participants'])) {
            $winner = $giveaway['participants'][array_rand($giveaway['participants'])];
            
            // Notify admin
            $telegram->sendMessage([
                'chat_id' => OWNER_ID,
                'text' => "🎉 Giveaway ended!\nWinner: $winner\nPrize: {$giveaway['prize']}"
            ]);
            
            // Notify winner
            try {
                $users = json_decode(file_get_contents(DATA_PATH . 'users.json'), true);
                $telegram->sendMessage([
                    'chat_id' => $users[$winner]['chat_id'],
                    'text' => "🎊 Congratulations! You won the giveaway!\n\n🏆 Prize: {$giveaway['prize']}\n\nContact admin to claim your prize."
                ]);
            } catch (Exception $e) {
                $log->error("Failed to notify giveaway winner: " . $e->getMessage());
            }
        } else {
            $telegram->sendMessage([
                'chat_id' => OWNER_ID,
                'text' => "❌ Giveaway ended with no participants!"
            ]);
        }
    }
}
?>