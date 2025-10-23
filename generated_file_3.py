<?php
function handleError($errno, $errstr, $errfile, $errline) {
    global $log;
    
    $error_message = "Error [$errno] $errstr in $errfile on line $errline";
    $log->error($error_message);
    
    // Send error to admin
    if (defined('OWNER_ID')) {
        $telegram = new Api(BOT_TOKEN);
        $telegram->sendMessage([
            'chat_id' => OWNER_ID,
            'text' => "⚠️ Bot Error:\n$error_message"
        ]);
    }
    
    return true;
}

set_error_handler('handleError');

function handleException($exception) {
    global $log;
    
    $error_message = "Uncaught Exception: " . $exception->getMessage();
    $log->error($error_message);
    
    // Send error to admin
    if (defined('OWNER_ID')) {
        $telegram = new Api(BOT_TOKEN);
        $telegram->sendMessage([
            'chat_id' => OWNER_ID,
            'text' => "⚠️ Bot Exception:\n$error_message"
        ]);
    }
}

set_exception_handler('handleException');
?>