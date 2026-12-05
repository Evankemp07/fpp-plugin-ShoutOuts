<?php
// API routes for the Shout Outs page, under /api/plugin/fpp-plugin-ShoutOuts/.
// Each one hands the request to shoutouts.py, which does the work and answers
// in JSON. The ElevenLabs key is kept in plugindata/ (mode 0600) and is never
// sent back to the browser.
//
//   GET  status          queue, history, settings and what the player is doing
//   POST do              {"verb": ..., ...}: every change (see api() in shoutouts.py)
//   GET  audio?id=...    a shout-out's voice, for listening on the page
//   GET  audio?voice=... ElevenLabs' sample of a voice (fetched by the player,
//                        since FPP's security policy blocks it in the browser)

function getEndpointsfpppluginShoutOuts() {
    return array(
        array('method' => 'GET', 'endpoint' => 'status', 'callback' => 'fpppluginShoutOutsStatus'),
        array('method' => 'POST', 'endpoint' => 'do', 'callback' => 'fpppluginShoutOutsDo'),
        array('method' => 'GET', 'endpoint' => 'audio', 'callback' => 'fpppluginShoutOutsAudio'),
    );
}

// Runs "shoutouts.py api <verb>" with $input as JSON on stdin; returns its answer.
function fpppluginShoutOutsRun($verb, $input) {
    global $settings;
    @set_time_limit(180);
    $script = dirname(__FILE__) . '/shoutouts.py';
    $env = array(
        'MEDIADIR' => $settings['mediaDirectory'],
        'PATH' => '/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin',
        'HOME' => '/home/fpp',
        'LANG' => 'C.UTF-8',
    );
    $spec = array(0 => array('pipe', 'r'), 1 => array('pipe', 'w'), 2 => array('pipe', 'w'));
    $proc = proc_open(array('python3', $script, 'api', $verb), $spec, $pipes, null, $env);
    if (!is_resource($proc)) {
        return array('ok' => false, 'message' => "Couldn't start python3.");
    }
    fwrite($pipes[0], json_encode($input === null ? new stdClass() : $input));
    fclose($pipes[0]);
    $out = stream_get_contents($pipes[1]);
    $err = stream_get_contents($pipes[2]);
    fclose($pipes[1]);
    fclose($pipes[2]);
    proc_close($proc);
    $answer = json_decode($out, true);
    if (!is_array($answer)) {
        $answer = array('ok' => false, 'message' => 'The plugin gave no answer. ' . substr(trim($err), -300));
    }
    return $answer;
}

function fpppluginShoutOutsStatus() {
    return json(fpppluginShoutOutsRun('status', null));
}

function fpppluginShoutOutsDo() {
    $in = json_decode(file_get_contents('php://input'), true);
    $verb = (is_array($in) && isset($in['verb'])) ? (string)$in['verb'] : '';
    if (!preg_match('/^[A-Za-z]{2,20}$/', $verb)) {
        http_response_code(400);
        return json(array('ok' => false, 'message' => 'Unknown request.'));
    }
    $answer = fpppluginShoutOutsRun($verb, $in);
    if (empty($answer['ok'])) {
        http_response_code(400);
    }
    return json($answer);
}

function fpppluginShoutOutsAudio() {
    $id = isset($_GET['id']) ? (string)$_GET['id'] : '';
    $voice = isset($_GET['voice']) ? (string)$_GET['voice'] : '';
    if ($voice !== '' && preg_match('/^[0-9A-Za-z_-]{4,80}$/', $voice)) {
        $answer = fpppluginShoutOutsRun('samplePath', array('voice' => $voice));
    } elseif (preg_match('/^[0-9A-Za-z-]{4,60}$/', $id)) {
        $answer = fpppluginShoutOutsRun('audioPath', array('id' => $id));
    } else {
        http_response_code(400);
        return json(array('ok' => false, 'message' => 'Unknown shout-out.'));
    }
    $path = isset($answer['path']) ? $answer['path'] : '';
    if (empty($answer['ok']) || !is_file($path)) {
        http_response_code(404);
        return json($answer);
    }
    header('Content-Type: ' . (substr($path, -4) === '.mp3' ? 'audio/mpeg' : 'audio/wav'));
    header('Content-Length: ' . filesize($path));
    header('Cache-Control: no-store');
    readfile($path);
    exit(0);
}
?>
