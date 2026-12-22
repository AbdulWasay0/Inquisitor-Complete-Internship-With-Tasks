const chatWindow = document.getElementById('chatWindow');
const form = document.getElementById('chatForm');
const input = document.getElementById('input');

function appendMessage({from='maa', text, typing=false}){
  const msg = document.createElement('div');
  msg.className = `message ${from}` + (typing? ' typing-row':'');
  const avatar = document.createElement('div');
  avatar.className = 'avatar';
  avatar.textContent = from === 'user' ? 'U' : 'M';
  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  bubble.innerHTML = text;
  msg.appendChild(avatar);
  msg.appendChild(bubble);
  chatWindow.appendChild(msg);
  chatWindow.scrollTop = chatWindow.scrollHeight;
  return msg;
}

function detectEmotion(text){
  const s = text.toLowerCase();
  if(/sad|unhappy|depress|lost my job|lost my job|i lost my job|broke|can't|cannot/.test(s)) return {emotion:'Sad', confidence:0.9};
  if(/happy|great|wonderful|excited|alhamdulillah|blessed/.test(s)) return {emotion:'Happy', confidence:0.9};
  if(/angry|frustrat|upset/.test(s)) return {emotion:'Angry', confidence:0.8};
  if(/confus|help|how|what|why/.test(s)) return {emotion:'Confused', confidence:0.7};
  return {emotion:'Neutral', confidence:0.6};
}

function maaReply(userText){
  const e = detectEmotion(userText);
  // Basic persona-driven templates
  if(e.emotion === 'Sad'){
    return `I'm truly sorry you're going through this. Please don't be too hard on yourself. If you'd like, share more — I'm here to listen. 💕`;
  }
  if(e.emotion === 'Happy'){
    return `That's wonderful to hear! Alhamdulillah. Your joy brings hope — would you like to share what made your day special? 😊`;
  }
  if(/donate|donation/.test(userText.toLowerCase())){
    return `Thank you for choosing kindness. Your contribution can help change a child's future. Would you like to donate online, by bank transfer, or learn about sponsorship plans?`;
  }
  if(/sponsor|sponsorship/.test(userText.toLowerCase())){
    return `Sponsoring a child is a beautiful choice. Would you like to see sponsorship plans, or start with a one-time conversation about how sponsorship works?`;
  }
  if(/volunteer|volunteering|volunteer/.test(userText.toLowerCase())){
    return `That's wonderful. ❤️ There are many ways to make a difference. Would you like to volunteer regularly, help at events, or support remotely?`;
  }
  // Default gentle reply
  return `Thank you for sharing. How can I help you further? If you prefer, choose one of the quick actions below.`;
}

// generate or return a session id stored in localStorage
function getSessionId(){
  let id = localStorage.getItem('maa_session_id');
  if(!id){
    id = 'sess-' + Date.now();
    localStorage.setItem('maa_session_id', id);
  }
  return id;
}

async function sendToServer(sessionId, text){
  try{
    const res = await fetch('http://127.0.0.1:8000/api/chat', {
      method: 'POST',
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify({session_id: sessionId, message: text})
    });
    if(!res.ok) throw new Error('server error');
    const j = await res.json();
    return j.reply;
  }catch(err){
    console.warn('Server unavailable, falling back to local persona:', err);
    return null;
  }
}

form.addEventListener('submit', async (e)=>{
  e.preventDefault();
  const text = input.value.trim();
  if(!text) return;
  appendMessage({from:'user', text});
  input.value = '';

  // show typing indicator
  const typingNode = appendMessage({from:'maa', text:'<span class="typing">MAA is typing...</span>', typing:true});

  const sessionId = getSessionId();
  // try server first
  const serverReply = await sendToServer(sessionId, text);

  // remove typing node
  typingNode.remove();

  if(serverReply){
    appendMessage({from:'maa', text:serverReply});
  } else {
    // fallback to local persona reply with simulated delay
    setTimeout(()=>{
      const reply = maaReply(text);
      appendMessage({from:'maa', text:reply});
    }, 400 + Math.random()*800);
  }
});

// quick actions
document.querySelectorAll('.quick').forEach(btn=>{
  btn.addEventListener('click', ()=>{
    const a = btn.dataset.action;
    if(a === 'donate'){
      appendMessage({from:'user', text:'I want to donate.'});
      setTimeout(()=> appendMessage({from:'maa', text:maaReply('donate')}),500);
    } else if(a === 'sponsor'){
      appendMessage({from:'user', text:'Tell me about sponsoring a child.'});
      setTimeout(()=> appendMessage({from:'maa', text:maaReply('sponsor')}),500);
    } else if(a === 'volunteer'){
      appendMessage({from:'user', text:'I want to volunteer.'});
      setTimeout(()=> appendMessage({from:'maa', text:maaReply('volunteer')}),500);
    } else if(a === 'learn'){
      appendMessage({from:'user', text:'Tell me about MAA.'});
      setTimeout(()=> appendMessage({from:'maa', text:'Every child deserves someone who believes in them. At MAA, we strive to make sure no child feels forgotten. Would you like to know our mission or recent success stories?'}),500);
    }
  });
});

// small accessibility: focus input on load
input.focus();