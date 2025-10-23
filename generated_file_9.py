<?php
function handleSupportCommand($chat_id, $text, $telegram, $log) {
    $user_id = getUserIdFromChatId($chat_id);
    $parts = explode(' ', $text, 2);
    
    if (isset($parts[1])) {
        $message = $parts[1];
        
        // Save support ticket
        $tickets = json_decode(file_get_contents(DATA_PATH . 'support_tickets.json'), true);
        $tickets[] = [
            'user_id' => $user_id,
            'chat_id' => $chat_id,
            'message' => $message,
            'timestamp' => date('Y-m-d H:i:s'),
            'status' => 'open'
        ];
        file_put_contents(DATA_PATH . 'support_tickets.json', json_encode($tickets, JSON_PRETTY_PRINT));
        
        // Notify admin
        $telegram->sendMessage([
            'chat_id' => OWNER_ID,
            'text' => "📩 New Support Ticket\n\n👤 User: $user_id\n💬 Message: $message\n\nReply with /reply $user_id [message]"
        ]);
        
        // Confirm to user
        $response = "✅ **Support Ticket Created!**\n\n";
        $response .= "📝 Your message has been sent to the admin.\n";
        $response .= "🔔 You'll receive a reply shortly.";
        
        $telegram->sendMessage([
            'chat_id' => $chat_id,
            'text' => $response,
            'parse_mode' => 'Markdown'
        ]);
    } else {
        $response = "❌ **Usage:**\n\n";
        $response .= "/support [your message]\n\n";
        $response .= "💡 Example:\n";
        $response .= "/support I need help with the key generation";
        
        $telegram->sendMessage([
            'chat_id' => $chat_id,
            'text' => $response,
            'parse_mode' => 'Markdown'
        ]);
    }
}

function handleAdminReply($chat_id, $text, $telegram, $log) {
    $parts = explode(' ', $text, 3);
    
    if (count($parts) >= 3 && is_numeric($parts[1])) {
        $user_id = (int)$parts[1];
        $reply_message = $parts[2];
        
        $users = json_decode(file_get_contents(DATA_PATH . 'users.json'), true);
        
        if (isset($users[$user_id])) {
            // Send reply to user
            $telegram->sendMessage([
                'chat_id' => $users[$user_id]['chat_id'],
                'text' => "📩 **Admin Reply**\n\n$reply_message\n\n💡 Reply with /support for follow-up",
                'parse_mode' => 'Markdown'
            ]);
            
            // Confirm to admin
            $telegram->sendMessage([
                'chat_id' => $chat_id,
                'text' => "✅ Reply sent to user $user_id"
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
            'text' => "❌ Usage: /reply [user_id] [message]"
        ]);
    }
}
?>