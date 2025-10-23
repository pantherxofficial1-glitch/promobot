<?php
function getReferralLink($user_id) {
    return "https://t.me/" . BOT_USERNAME . "?start=$user_id";
}

function getReferralCount($user_id) {
    $referrals = json_decode(file_get_contents(DATA_PATH . 'referrals.json'), true);
    return isset($referrals[$user_id]) ? count($referrals[$user_id]) : 0;
}

function processReferral($user_id, $referrer_id) {
    if ($referrer_id && $referrer_id != $user_id) {
        $referrals = json_decode(file_get_contents(DATA_PATH . 'referrals.json'), true);
        
        if (!isset($referrals[$referrer_id])) {
            $referrals[$referrer_id] = [];
        }
        
        if (!in_array($user_id, $referrals[$referrer_id])) {
            $referrals[$referrer_id][] = $user_id;
            file_put_contents(DATA_PATH . 'referrals.json', json_encode($referrals, JSON_PRETTY_PRINT));
            
            // Add coins to referrer
            addCoins($referrer_id, 1);
            
            // Update user's referred_by
            $users = json_decode(file_get_contents(DATA_PATH . 'users.json'), true);
            $users[$user_id]['referred_by'] = $referrer_id;
            file_put_contents(DATA_PATH . 'users.json', json_encode($users, JSON_PRETTY_PRINT));
            
            // Check for referral rewards
            checkReferralRewards($referrer_id);
        }
    }
}

function checkReferralRewards($user_id) {
    $referral_count = getReferralCount($user_id);
    $users = json_decode(file_get_contents(DATA_PATH . 'users.json'), true);
    $settings = json_decode(file_get_contents(DATA_PATH . 'settings.json'), true);
    
    foreach ($settings['referral_tiers'] as $tier) {
        if ($referral_count >= $tier['referrals'] && !in_array($tier['file'], $users[$user_id]['files_access'])) {
            $users[$user_id]['files_access'][] = $tier['file'];
            
            // Notify user
            $telegram = new Api(BOT_TOKEN);
            $telegram->sendMessage([
                'chat_id' => $users[$user_id]['chat_id'],
                'text' => "🎉 You've unlocked a new reward!\n\n🏆 Reward: {$tier['name']}\n📁 File: {$tier['file']}\n\nUse /files to download your reward."
            ]);
        }
    }
    
    file_put_contents(DATA_PATH . 'users.json', json_encode($users, JSON_PRETTY_PRINT));
}
?>