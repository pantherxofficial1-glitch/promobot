<?php
function sendNotifications($telegram, $log) {
    $notifications = json_decode(file_get_contents(DATA_PATH . 'notifications.json'), true);
    $users = json_decode(file_get_contents(DATA_PATH . 'users.json'), true);
    
    foreach ($notifications as $notification) {
        foreach ($users as $user_id => $user) {
            try {
                $telegram->sendMessage([
                    'chat_id' => $user['chat_id'],
                    'text' => "🔔 **Notification**\n\n" . $notification['message'],
                    'parse_mode' => 'Markdown'
                ]);
            } catch (Exception $e) {
                $log->error("Notification failed for $user_id: " . $e->getMessage());
            }
        }
    }
    
    // Clear notifications after sending
    file_put_contents(DATA_PATH . 'notifications.json', json_encode([], JSON_PRETTY_PRINT));
}

function checkMaintenanceNotifications($telegram) {
    $settings = json_decode(file_get_contents(DATA_PATH . 'settings.json'), true);
    
    if ($settings['maintenance']) {
        $users = json_decode(file_get_contents(DATA_PATH . 'users.json'), true);
        
        foreach ($users as $user) {
            $telegram->sendMessage([
                'chat_id' => $user['chat_id'],
                'text' => "⚠️ Maintenance mode is currently active. The bot may be temporarily unavailable."
            ]);
        }
    }
}
?>