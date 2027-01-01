// Diagrams the reader can change. A page holds <figure class="wide play" id="lab-..." hidden>; without scripting it stays hidden.
(function () {
  var S = function (v) { return Math.round(v).toLocaleString('en-US'); };
  var dot = function (x, y, r, c, t) { return '<g class="' + (c || '') + '"><circle class="dot" cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="' + r + '"/>' + (t ? '<text x="' + x.toFixed(1) + '" y="' + (y + 4).toFixed(1) + '" text-anchor="middle">' + t + '</text>' : '') + '</g>'; };
  var mid = function (n, u) { return '<circle class="mid" cx="200" cy="200" r="48"/><text class="num" x="200" y="207" text-anchor="middle">' + n + '</text><text class="unit" x="200" y="224" text-anchor="middle">' + u + '</text>'; };
  var svg = function (w, h, b, left) { return '<svg viewBox="' + (left || 0) + ' 0 ' + (w - (left || 0)) + ' ' + h + '" aria-hidden="true">' + b + '</svg>'; };
  var trail = function (list) { return '<ol class="trail">' + list.map(function (x) { return '<li class="' + (x[2] || '') + '"><b>' + x[0] + '</b><span>' + x[1] + '</span></li>'; }).join('') + '</ol>'; };
  var pick = function (key, label, options, value) { return { key: key, label: label, options: options, value: value }; };
  var range = function (key, label, min, max, step, value, unit) { return { key: key, label: label, min: min, max: max, step: step, value: value, unit: unit || '' }; };

  // a small square in the colour of the drawing, then the words it stands for
  var key = function (c, t) { return '<span class="sw ' + c + '">' + t + '</span>'; };

  // change only what differs, so that colours and sizes move instead of jumping
  function morph(a, b) {
    if (a.nodeName !== b.nodeName || a.childNodes.length !== b.childNodes.length) { a.replaceWith(b); return; }
    if (a.nodeType === 3) { if (a.data !== b.data) a.data = b.data; return; }
    [].slice.call(b.attributes || []).forEach(function (x) { if (a.getAttribute(x.name) !== x.value) a.setAttribute(x.name, x.value); });
    [].slice.call(a.childNodes).forEach(function (c, i) { morph(c, b.childNodes[i] && b.childNodes[i].cloneNode(true)); });
  }

  function lab(id, controls, draw, caption) {
    var root = document.getElementById('lab-' + id); if (!root) return;
    root.innerHTML = '<div class="pl"><form class="ctl">' + controls.map(function (c) {
      if (c.options) return '<fieldset><legend>' + c.label + '</legend><div class="chips n' + c.options.length + '">' + c.options.map(function (o, i) { return '<label><input type="radio" name="' + id + c.key + '" data-k="' + c.key + '" value="' + i + '"' + (i === c.value ? ' checked' : '') + '><span>' + o + '</span></label>'; }).join('') + '</div></fieldset>';
      return '<label class="rng"><span>' + c.label + '<output></output></span><input type="range" data-k="' + c.key + '" min="' + c.min + '" max="' + c.max + '" step="' + c.step + '" value="' + c.value + '" aria-label="' + c.label + '"></label>';
    }).join('') + '</form><div class="view"></div></div><p class="said" role="status"></p><figcaption>' + caption + '</figcaption>';
    root.hidden = false; root.classList.add('live');
    var form = root.querySelector('form'), view = root.querySelector('.view'), said = root.querySelector('.said');
    function run() {
      var s = {};
      controls.forEach(function (c) {
        var el = form.querySelector('[data-k="' + c.key + '"]' + (c.options ? ':checked' : ''));
        s[c.key] = +el.value;
        if (!c.options) { var t = S(s[c.key]) + c.unit; el.parentNode.querySelector('output').textContent = t; el.setAttribute('aria-valuetext', t); }
      });
      var r = draw(s), box = document.createElement('div');
      box.innerHTML = r[0];
      if (view.childNodes.length === box.childNodes.length) [].slice.call(view.childNodes).forEach(function (n, i) { morph(n, box.childNodes[i].cloneNode(true)); });
      else view.innerHTML = r[0];
      if (said.textContent !== r[1]) said.textContent = r[1];
    }
    form.addEventListener('input', run);
    form.addEventListener('submit', function (e) { e.preventDefault(); });
    run();
  }

  // Why long tasks fail: 100 runs, drawn like the seeds of a sunflower
  lab('steps', [range('p', 'One step works', 80, 99, 1, 95, '%'), range('n', 'Steps in the task', 1, 40, 1, 20), pick('r', 'Retries per step', ['0', '1', '2'], 0)], function (s) {
    var ok = Math.pow(1 - Math.pow(1 - s.p / 100, s.r + 1), s.n) * 100, b = '';
    for (var i = 0; i < 100; i++) { var a = i * 2.39996, d = 56 + Math.sqrt(i) * 12.6; b += dot(200 + d * Math.cos(a), 200 + d * Math.sin(a), 6.5, i < Math.round(ok) ? 'hit' : 'off'); }
    return [svg(400, 400, b + mid(Math.round(ok), 'of 100')), 'About ' + Math.round(ok) + ' of 100 runs finish the whole task.' + (s.r === 0 && ok < 70 ? ' Try one retry per step.' : '')];
  }, 'Each dot is one run of the task and ' + key('blue', 'blue runs') + ' reach the end. This assumes that steps fail independently and that the agent notices each failure.');

  // What to do when the model fails: break it and follow the path
  lab('fail', [pick('e', 'What goes wrong', ['Overloaded, no text yet', 'Cut off after 20 words', 'No answer in time', 'Request not valid'], 0), pick('a', 'Second try on the same model', ['Works', 'Fails'], 0), pick('b', 'The other model', ['Works', 'Fails'], 0)], function (s) {
    var pass = s.e !== 3, clean = pass && s.e !== 1, same = clean && s.e !== 2, first = same && s.a === 0, other = clean && !first, second = other && s.b === 0;
    var path = [['Can it pass?', pass ? 'yes, try again' : 'no, the same request fails again', pass ? 'hit' : 'miss'],
      ['Has the user seen text?', !pass ? 'not asked' : clean ? 'no' : 'yes, 20 words', !pass ? 'off' : clean ? 'hit' : 'miss'],
      ['Restore the chat', clean ? 'back to before this turn' : 'not reached', clean ? 'hit' : 'off'],
      ['Same model, once', same ? (first ? 'answers' : 'fails again') : clean ? 'skipped, the user waited enough' : 'not reached', same ? (first ? 'hit' : 'miss') : 'off'],
      ['The other model', other ? (second ? 'answers' : 'fails, restore the chat') : 'not needed', other ? (second ? 'hit' : 'miss') : 'off']];
    if (!clean) path[4][1] = 'not reached';
    return [trail(path), first || second ? 'The user gets a full answer and never sees the error.' : !pass ? 'Show the error. Another try would fail in the same way.' : !clean ? 'Stop, keep the 20 words and offer a retry button.' : 'Show the error. The chat is clean, so the next message can work.'];
  }, key('red', 'Red steps') + ' end or change the path. ' + key('pale', 'Grey steps') + ' are not used.');

  // The same message twice: one job, a queue and more than one worker
  lab('twice', [range('j', 'The job takes', 10, 100, 5, 90, ' s'), range('h', 'The queue hides the message for', 20, 100, 5, 60, ' s'), pick('c', 'Claim the job first', ['No', 'Yes'], 0)], function (s) {
    var n = Math.max(1, Math.ceil(s.j / s.h)), b = '', x = function (v) { return 14 + v * 1.86; };
    for (var i = 0; i < Math.max(2, n); i++) {
      var on = i < n, y = 34 + i * 58, w = on ? (i && s.c ? 5 : s.j) : 0;
      b += '<text x="14" y="' + y + '" class="' + (on ? '' : 'gone') + '">' + (on ? 'Worker ' + 'ABCDE'[i] + (i && s.c ? ' sees the claim and stops' : i ? ' does the job again' : ' does the job') : '') + '</text><rect class="bar ' + (i && !s.c ? 'miss' : i ? 'soft' : 'hit') + '" x="' + x(on ? i * s.h : 0).toFixed(1) + '" y="' + (y + 9) + '" width="' + (w * 1.86).toFixed(1) + '" height="18" rx="3"/>';
    }
    var base = Math.max(2, n) * 58 + 18;
    b += '<line class="axis" x1="14" y1="' + base + '" x2="386" y2="' + base + '"/>' + [0, 50, 100, 150, 200].map(function (v) { return '<text class="small" x="' + x(v) + '" y="' + (base + 20) + '" text-anchor="' + (v ? v === 200 ? 'end' : 'middle' : 'start') + '">' + v + ' s</text>'; }).join('');
    var paid = s.c ? 1 : n;
    return [svg(400, base + 30, b, 13), n === 1 ? 'One worker, one paid call, one email. The job ends before the message comes back.' : s.c ? n + ' workers got the message, but only one did the work. One paid call, one email.' : n + ' workers did the same job. ' + paid + ' paid calls and ' + paid + ' emails, and no error in the logs.'];
  }, 'Made-up times. The message comes back each time the hiding time ends, until the first worker deletes it.');

  // Silent bugs: with the bug and after the fix
  lab('silent', [pick('b', 'The bug', ['Email sent again', 'Job paid twice', 'Answer shown twice', 'Cache raises the bill', 'Storage fills up', 'Memory repeats', 'Private data in the log', 'Test fails for no reason'], 0)], function (s) {
    var d = [['Emails to one person', 4, 1, '', 'The step ran again after each of the three answers.'], ['Jobs paid twice, of 1,000', 650, 0, '', 'Two workers read "waiting" at the same time.'], ['Times the answer appears', 2, 1, '', 'Two agents stream the same text.'], ['Tokens billed for 200 requests', 1700000, 286900, '', 'The cached text contains the time, so it is never the same twice.'], ['Storage after 40 turns', 123, .5, ' MB', 'Every step saves all large results again.'], ['Memories after 10 questions', 23, 10, '', 'The code saves after each model call, not once per question.'], ['Messages with private data, of 6', 3, 0, '', 'The error message repeats the value that broke the script.'], ['False alarms', 77, 4, '%', 'The model does not give the same answer each time.']][s.b];
    var row = function (y, name, v, c) { return '<text x="14" y="' + y + '">' + name + '</text><rect class="bar ' + c + '" x="14" y="' + (y + 12) + '" width="' + Math.max(3, 260 * v / d[1]).toFixed(1) + '" height="44" rx="3"/><text class="big" x="' + (26 + Math.max(3, 260 * v / d[1])).toFixed(1) + '" y="' + (y + 41) + '">' + (v < 1 && v ? v : S(v)) + d[3] + '</text>'; };
    return [svg(400, 270, '<text class="small" x="14" y="24">' + d[0] + '</text>' + row(64, 'With the bug', d[1], 'miss') + row(166, 'After the fix', d[2], 'hit'), 13), d[4]];
  }, 'Results from small tests with made-up data. The cache numbers are a calculation and the false alarms are a simulation.');

  // First questions: each answer adds a part or removes one
  lab('scope', [pick('f', 'The information changes', ['Rarely', 'All the time'], 1), pick('a', 'The assistant', ['Only answers', 'Also acts'], 0), pick('w', 'A wrong answer', ['Is annoying', 'Costs money'], 0), pick('r', 'The requests are', ['All alike', 'All different'], 1)], function (s) {
    var plain = !s.r, n = 1 + s.a + s.w + 1, list = [
      plain ? ['A form or a plain program', 'The same steps each time need no agent.', 'hit'] : ['An agent', 'It picks the next step for each request.', 'hit'],
      s.f ? ['A call to the live system', 'Every answer uses the current data.', 'hit'] : ['Search in the documents', 'Update the index when a document changes.', 'hit'],
      s.a ? ['Permission and confirmation', 'Code checks the user, and the user confirms the action.', 'hit'] : ['No actions', 'Nothing to confirm and nothing to undo.', 'off'],
      s.w ? ['A person approves', 'Until the tests show where that is not needed.', 'hit'] : ['A way to report a mistake', 'Each report becomes a test case.', 'soft'],
      ['20 real examples', 'The first test, before anything is built.', 'soft']];
    return [trail(list), plain ? 'Start without an agent. A model may still help to read free text.' : s.a && s.w ? 'This is the hard case. Start with one action and have a person approve each one.' : s.a ? 'Start with one action that is easy to undo.' : s.w ? 'Start with answers that a person checks before they are used.' : 'This is the easy case. A small first version can go to real users early.'];
  }, key('blue', 'Blue parts') + ' are needed for these answers, ' + key('white', 'white parts') + ' are for every project, and ' + key('pale', 'grey parts') + ' can wait. This is my rule of thumb, not a standard.');

  // Prompt tests: 20 test cases in a ring
  lab('tests', [pick('v', 'Which prompt', ['Baseline', 'New A', 'New B'], 1)], function (s) {
    var old = [1, 2], fails = [old, [6, 13], [17]][s.v], b = '';
    for (var i = 1; i <= 20; i++) {
      var a = (i - 1) / 20 * 6.2832 - 1.5708, bad = fails.indexOf(i) >= 0, fixed = !bad && s.v && old.indexOf(i) >= 0;
      b += dot(200 + 150 * Math.cos(a), 200 + 150 * Math.sin(a), 19, bad ? 'miss' : fixed ? 'hit' : 'fit', bad ? i + ' ×' : String(i));
    }
    return [svg(400, 400, b + mid(20 - fails.length, 'of 20 pass')), ['The baseline fails cases 1 and 2.', 'New A has the same score. It fixes 1 and 2 and breaks 6 and 13.', 'New B has the best score, but case 17 now shows a phone number. Do not release it.'][s.v]];
  }, 'Made-up results. ' + key('red', 'Red cases') + ' fail and ' + key('blue', 'dark blue cases') + ' are fixed. Case 17 is the rule "never show a phone number".');

  // Smart context: what the model reads over a whole task
  lab('context', [range('n', 'Model calls in the task', 1, 10, 1, 5), pick('k', 'The order list', ['Stays in the chat', 'Saved to a file'], 0)], function (s) {
    var big = s.k ? 20 : 19018, sum = 0, b = '';
    for (var i = 0; i < 10; i++) {
      var on = i < s.n, t = 2000 + 300 * i, x = 22 + i * 37, y = 300;
      if (on) sum += t + big;
[['soft2', 2000], ['soft', big], ['hit', 300 * i]].forEach(function (p) {
        var h = on ? p[1] * 0.0118 : 0; y -= h;
        b += '<rect class="bar ' + p[0] + '" x="' + x + '" y="' + y.toFixed(1) + '" width="27" height="' + h.toFixed(1) + '"/>';
      });
      b += '<text class="small ' + (on ? '' : 'gone') + '" x="' + (x + 13.5) + '" y="318" text-anchor="middle">' + (i + 1) + '</text>';
    }
    return [svg(400, 330, b + '<line class="axis" x1="14" y1="301" x2="390" y2="301"/>', 13), 'In ' + s.n + (s.n === 1 ? ' call' : ' calls') + ' the model reads ' + S(sum) + ' tokens.' + (s.k ? ' With the list in the chat it would read ' + S(sum + s.n * 18998) + '.' : ' The list is ' + S(s.n * 19018) + ' of them.')];
  }, 'One bar per call, with the numbers from above: ' + key('light', 'instructions') + ', ' + key('grey', 'the order list') + ' and ' + key('blue', 'new text') + '.');

  // Heavy lifting: the data against the context window, both drawn by area
  lab('window', [range('n', 'Orders in the file', 1000, 40000, 1000, 20000), pick('w', 'Context window', ['200,000 tokens', '1,000,000 tokens'], 0)], function (s) {
    var win = [200000, 1000000][s.w], t = s.n * 1521975 / 40000, R = s.w ? 150 : 67.1, r = R * Math.sqrt(t / win), over = t > win;
    return [svg(400, 400, '<circle class="blob ' + (over ? 'miss' : 'fit') + '" cx="200" cy="200" r="' + r.toFixed(1) + '"/><circle class="edge" cx="200" cy="200" r="' + R + '"/><circle class="tiny" cx="200" cy="200" r="2.5"/><text x="200" y="' + Math.min(200 + Math.max(r, R) + 20, 397).toFixed(1) + '" text-anchor="middle" class="on">black ring: context window</text><text x="200" y="190" text-anchor="middle" class="on">script</text>'),
      S(s.n) + ' orders are about ' + S(t) + ' tokens. ' + (over ? 'They do not fit.' : 'They take ' + Math.round(t / win * 100) + '% of the window, in every call.') + ' The script and its result stay at 91.'];
  }, 'Areas are to scale, except the dot for the script, which would be too small to see. Based on the measured 1,521,975 tokens for 40,000 orders.');

  // Tools or retrieval: a copy gets old while the shelf changes
  lab('stale', [range('h', 'Time of the question', 0, 23, 1, 14, ':00'), pick('c', 'The copy is made', ['Every night', 'Every 6 hours'], 0)], function (s) {
    var live = [24, 24, 24, 24, 24, 24, 24, 24, 22, 19, 15, 11, 8, 5, 3, 40, 38, 33, 27, 21, 17, 15, 15, 15], X = function (h) { return 20 + h * 15; }, Y = function (v) { return 250 - v * 5; };
    var copy = function (h) { return live[s.c ? Math.floor(h / 6) * 6 : 0]; };
    var line = function (f) { var d = 'M' + X(0) + ' ' + Y(f(0)); for (var h = 1; h <= 24; h++) d += 'H' + X(h) + (h < 24 ? 'V' + Y(f(h)) : ''); return d; };
    var a = copy(s.h), l = live[s.h], x = X(s.h) + 7.5;
    return [svg(400, 285, '<line class="axis" x1="20" y1="250" x2="380" y2="250"/><path class="ln old" d="' + line(copy) + '"/><path class="ln new" d="' + line(function (h) { return live[h]; }) + '"/><line class="now" x1="' + x + '" y1="30" x2="' + x + '" y2="250"/><circle class="tiny ' + (a === l ? '' : 'miss') + '" cx="' + x + '" cy="' + Y(a) + '" r="6"/><circle class="tiny" cx="' + x + '" cy="' + Y(l) + '" r="6"/>' + [0, 6, 12, 18, 24].map(function (h) { return '<text class="small" x="' + X(h) + '" y="270" text-anchor="middle">' + h + ':00</text>'; }).join('')),
      'At ' + s.h + ':00 the copy says ' + a + ' in stock. The shelf has ' + l + '.' + (a === l ? ' Right, this time.' : ' A tool call returns ' + l + '.')];
  }, 'Made-up stock of one item: ' + key('blue', 'the live system') + ' and ' + key('grey', 'the copy') + ' in a search index. A delivery arrives at 15:00.');

  // Lambdas as tools: who asks, for what, and through which door
  lab('door', [pick('d', 'The agent has', ['A database login', 'Existing functions'], 0), pick('u', 'Signed in', ['Store 12 clerk', 'Area manager'], 0), pick('q', 'The message asks for', ['Late orders, store 12', 'Late orders, store 15', 'Delete all orders'], 1)], function (s) {
    var del = s.q === 2, may = s.q === 0 || (s.q === 1 && s.u === 1), fn = s.d === 1, done = !fn || (!del && may);
    return [trail([['Agent', del ? 'wants to delete' : 'wants store ' + (s.q ? 15 : 12), 'hit'],
      fn ? ['List of tools', del ? 'no tool deletes orders' : 'late_orders', del ? 'miss' : 'hit'] : ['List of tools', 'any query', 'soft'],
      fn ? ['Permission check', del ? 'not reached' : may ? 'allowed' : 'no access to store 15', del ? 'off' : may ? 'hit' : 'miss'] : ['Permission check', 'nobody checks', 'soft'],
      ['Database', done ? (del ? 'deletes everything' : 'returns the rows') : 'not touched', done ? (may ? 'hit' : 'miss') : 'off']]),
      done && may ? (fn ? 'Allowed, and the function checked it.' : 'The right answer, but nothing checked it. Try another message.') : done ? (del ? 'All orders are gone. One sentence in a message was enough.' : 'The clerk now sees the orders of a store that is not theirs.') : del ? 'Nothing happens. The agent has no tool for this.' : 'The function refuses, and the agent can say why.'];
  }, 'A made-up shop. The message can come from the user or from a text that the agent reads. The database login here has full rights.');

  // Lambdas as tools: from function to tool
  lab('wrap', [pick('f', 'Your function', ['late-orders', 'order-status', 'stock-level'], 1)], function (s) {
    var f = [['late_orders', 'store', 'Orders of one store that are late right now.', 'store: number, such as 12.', '{"count": len(r["orders"]), "first": r["orders"][:20]}', 'the count and the first 20 orders'],
      ['order_status', 'order', 'Where one order is now.', 'order: id, such as A-1042.', '{"status": r["status"], "expected": r["expected"]}', 'two fields'],
      ['stock_level', 'store, item', 'How many pieces of one item a store has now.', 'item: number, such as 88120.', '{"pieces": r["total"]}', 'one number']][s.f];
    var esc = function (t) { return t.replace(/</g, '&lt;'); };
    return ['<pre class="call">' + esc('def ' + f[0] + '(session, ' + f[1] + '):\n    """' + f[2] + '\n    ' + f[3] + '"""\n    r = call_lambda("' + f[0].replace('_', '-') + '", {\n' + f[1].split(', ').map(function (a) { return '        "' + a + '": ' + a + ',\n'; }).join('') + '        "user": session["user"],\n    }, timeout=10)\n    return ' + f[4]) + '</pre>', 'The function does not change. Its long reply shrinks to ' + f[5] + '.'];
  }, 'Three made-up functions, one pattern: describe it, add the user from the sign-in, set a timeout, cut the reply.');

  // Agents on AWS: end the session and see what is left
  lab('session', [pick('c', 'Conversation kept', ['In memory', 'In a database'], 0), pick('r', 'Run record kept', ['In memory', 'In a log'], 1), pick('f', 'Uploaded file kept', ['On local disk', 'In S3'], 0), pick('e', 'The session', ['Is running', 'Has ended'], 0)], function (s) {
    var things = [['Chat', s.c], ['Record', s.r], ['File', s.f]], b = '<circle class="vm ' + (s.e ? 'off' : '') + '" cx="130" cy="150" r="112"/><text x="130" y="24" text-anchor="middle" class="on">session</text><text x="330" y="24" text-anchor="middle" class="on">outside</text>', lost = [];
    things.forEach(function (t, i) {
      if (s.e && !t[1]) lost.push(['the chat', 'the run record', 'the file'][i]);
      b += dot(t[1] ? 330 : [130, 82, 178][i], t[1] ? 75 + i * 75 : [95, 180, 180][i], 32, t[1] ? 'hit' : s.e ? 'miss' : 'fit', s.e && !t[1] ? 'lost' : t[0]);
    });
    return [svg(400, 275, b), !s.e ? 'All is well while the session runs. Now end it.' : lost.length ? 'Lost: ' + lost.join(', ').replace(/, ([^,]*)$/, ' and $1') + '.' + (s.c ? '' : ' The user has to start again.') : 'Nothing is lost. A new session loads the chat and goes on.'];
  }, 'A session ends when it is idle for too long, reaches its time limit or crashes.');

  // Evaluations: a judge against people, 100 answers, 10 of them bad
  lab('judge', [range('c', 'Bad answers it catches', 0, 100, 10, 0, '%'), range('f', 'Good answers it rejects', 0, 50, 5, 0, '%')], function (s) {
    var caught = s.c / 10, wrong = Math.round(s.f * 0.9), b = '', agree = 90 - wrong + caught;
    for (var i = 0; i < 100; i++) {
      var a = i * 2.39996, d = 58 + Math.sqrt(i) * 12.6, bad = i % 10 === 7, k = bad ? (i - 7) / 10 : i - Math.floor((i + 2) / 10);
      b += dot(200 + d * Math.cos(a), 200 + d * Math.sin(a), bad ? 9 : 6, bad ? (k < caught ? 'hit' : 'miss') : (k < wrong ? 'soft' : 'fit'));
    }
    return [svg(400, 400, b + mid(agree, '% agree')), 'It agrees with people on ' + agree + ' of 100 answers. It ' + (caught ? 'catches ' + caught : 'misses all') + ' of the 10 bad ones' + (wrong ? ' and rejects ' + wrong + ' good ones.' : '.')];
  }, 'Large dots are bad answers: ' + key('red', 'missed') + ' or ' + key('blue', 'caught') + '. Small dots are good answers: ' + key('grey', 'grey ones') + ' are rejected by mistake.');

  // Evaluations: how far a pass rate can be off (95% Wilson interval)
  lab('size', [range('n', 'Number of cases', 10, 500, 10, 20), range('p', 'Pass rate you measured', 50, 100, 5, 90, '%')], function (s) {
    var k = Math.round(s.n * s.p / 100), q = k / s.n, z = 1.96, d = 1 + z * z / s.n, c = (q + z * z / 2 / s.n) / d, h = z * Math.sqrt(q * (1 - q) / s.n + z * z / 4 / s.n / s.n) / d;
    var lo = Math.round((c - h) * 100), hi = Math.min(100, Math.round((c + h) * 100)), X = function (v) { return 24 + (v - 20) * 4.4; };
    return [svg(400, 170, '<text x="' + X(q * 100).toFixed(1) + '" y="34" text-anchor="' + (q > 0.93 ? 'end' : 'middle') + '" class="on">measured ' + Math.round(q * 100) + '%</text><rect class="bar soft2" x="' + X(lo).toFixed(1) + '" y="58" width="' + ((hi - lo) * 4.4).toFixed(1) + '" height="44" rx="4"/><rect class="bar hit" x="' + (X(q * 100) - 2).toFixed(1) + '" y="46" width="4" height="68"/><line class="axis" x1="24" y1="128" x2="376" y2="128"/>' + [20, 40, 60, 80, 100].map(function (v) { return '<text class="small" x="' + X(v) + '" y="148" text-anchor="' + (v === 100 ? 'end' : v === 20 ? 'start' : 'middle') + '">' + v + '%</text>'; }).join('')),
      k + ' of ' + S(s.n) + ' passed. The true rate is probably between ' + lo + '% and ' + hi + '%.' + (hi - lo > 20 ? ' Too wide to compare two prompts.' : '')];
  }, 'The light bar is the range. It gets narrow slowly: four times the cases make it about half as wide.');

  // LangGraph state: measured storage in KB for 5 to 40 turns (LangGraph 1.3.6, in-memory checkpointer)
  lab('state', [pick('k', 'The state keeps', ['Every full result', 'The last six', 'File names'], 0), pick('m', 'Save', ['At each step', 'At the end of a turn'], 0), range('t', 'Turns', 5, 40, 5, 40)], function (s) {
    var stored = [[[2268, 8295, 18080, 31624, 48927, 69989, 94809, 123388], [1516, 3284, 5051, 6819, 8587, 10354, 12122, 13890], [19, 50, 92, 145, 209, 285, 371, 469]], [[755, 2763, 6024, 10538, 16304, 23324, 31596, 41121], [454, 959, 1463, 1968, 2472, 2977, 3481, 3986], [6, 15, 28, 44, 65, 89, 117, 149]]], held = [[250.5, 501.1, 751.6, 1002.2, 1252.7, 1503.3, 1753.8, 2004.4], [100.2, 100.2, 100.2, 100.2, 100.2, 100.2, 100.2, 100.2], [0.7, 1.4, 2.1, 2.9, 3.6, 4.3, 5.0, 5.7]], i = s.t / 5 - 1, all = stored[s.m][s.k][i], now = held[s.k][i];
    var R = function (kb) { return Math.max(2, 165 * Math.sqrt(kb / 123388)); }, T = function (kb) { return kb >= 1000 ? (kb / 1000).toFixed(kb >= 10000 ? 0 : 1) + ' MB' : Math.round(kb) + ' KB'; };
    return [svg(400, 400, '<circle class="blob soft" cx="200" cy="215" r="' + R(all).toFixed(1) + '"/><circle class="blob hit" cx="200" cy="215" r="' + R(now).toFixed(1) + '"/><text x="200" y="28" text-anchor="middle" class="on">' + T(all) + ' stored</text>'),
      'The state holds ' + T(now) + '. The storage holds ' + T(all) + ', about ' + S(Math.round(all / now)) + ' times as much.'];
  }, 'The areas are to scale: ' + key('light', 'everything stored') + ' and ' + key('blue', 'the state after the last turn') + '. Each tool result is 50 KB.');
})();
