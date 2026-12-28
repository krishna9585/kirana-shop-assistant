const state={sessionId:crypto.randomUUID(),language:localStorage.getItem("kirana-language")||"en",pendingBill:null,voiceReplyPending:false};
const $=id=>document.getElementById(id);
const UI={
 en:{title:"Smart Shop Assistant",chat_title:"Kirana Assistant",reset_button:"Demo Reset",today_sales:"Today's Sales",low_stock_label:"Low Stock",expiring:"Expiring Soon",khata_outstanding:"Khata Outstanding",stock_overview:"Stock Overview",refresh:"Refresh",confirm_reset:"Reset demo data?",reset_details:"This restores 20 products and clears sales and khata.",cancel:"Cancel",receipt:"Pending Receipt",grand_total:"Grand Total",approve:"Approve",reject:"Reject",approved:"Approved",rejected:"Rejected",processing:"Processing...",greeting:"Hello! I can help with stock, approved bills, sales, supplier drafts, khata, and expiry.",reset_done:"Demo reset complete. The 20-product seed data is restored.",voice_unsupported:"Voice input is not supported by this browser.",listening:"Listening...",voice_error:"Voice error",dashboard_error:"Dashboard refresh failed.",language_set:"Language set to English.",input:"Ask about stock, bills, khata...",provider_gemini:"Gemini Ready",provider_groq:"Groq Ready",provider_deterministic:"Deterministic fallback",provider_pending:"AI configured; connection not verified",low_tool:"Products below reorder level.",stock_tool:"Look up available quantity and price.",bill_tool:"Prepare a pending bill; owner approval is required.",sales_tool:"Summarize sales, cost, and profit.",mcp_ready:"MCP Ready",quick_bill:"Bill Demo Rs225",quick_stock:"Check Stock",quick_low:"Low Stock",quick_sales:"Sales Summary",quick_supplier:"Supplier Draft",quick_khata:"Khata Check",stop_voice:"Stop speaking",photo_button:"Upload product photo",voice_button:"Start voice input",send:"Send",photo_unavailable:"Vision is unavailable. No product was identified and no bill was created.",photo_invalid:"The uploaded image is invalid."},
 te:{title:"స్మార్ట్ షాప్ సహాయకుడు",chat_title:"కిరాణా సహాయకుడు",reset_button:"డెమో రీసెట్",today_sales:"ఈరోజు అమ్మకాలు",low_stock_label:"తక్కువ నిల్వ",expiring:"గడువు త్వరలో",khata_outstanding:"మొత్తం ఖాతా బాకీ",stock_overview:"స్టాక్ వివరాలు",refresh:"నవీకరించు",confirm_reset:"డెమో డేటాను రీసెట్ చేయాలా?",reset_details:"20 వస్తువులు తిరిగి వస్తాయి; అమ్మకాలు, ఖాతా తొలగుతాయి.",cancel:"రద్దు",receipt:"పెండింగ్ రసీదు",grand_total:"మొత్తం",approve:"ఆమోదించండి",reject:"తిరస్కరించండి",approved:"ఆమోదించబడింది",rejected:"తిరస్కరించబడింది",processing:"ప్రాసెస్ చేస్తున్నాను...",greeting:"నమస్తే! స్టాక్, బిల్లులు, అమ్మకాలు, సరఫరాదారు ముసాయిదాలు, ఖాతా, గడువు వివరాల్లో సహాయం చేస్తాను.",reset_done:"డెమో రీసెట్ పూర్తయింది. 20 వస్తువుల ప్రారంభ డేటా తిరిగి వచ్చింది.",voice_unsupported:"ఈ బ్రౌజర్‌లో వాయిస్ ఇన్‌పుట్ అందుబాటులో లేదు.",listening:"వింటున్నాను...",voice_error:"వాయిస్ లోపం",dashboard_error:"డాష్‌బోర్డ్ నవీకరణ విఫలమైంది.",language_set:"భాష తెలుగుగా మార్చబడింది.",input:"స్టాక్, బిల్లులు లేదా ఖాతా గురించి అడగండి...",provider_gemini:"Gemini సిద్ధంగా ఉంది",provider_groq:"Groq సిద్ధంగా ఉంది",provider_deterministic:"నిర్ణయాత్మక ప్రత్యామ్నాయం",provider_pending:"AI అమరిక ఉంది; కనెక్షన్ ఇంకా నిర్ధారించలేదు",low_tool:"రీ ఆర్డర్ స్థాయి కంటే తక్కువ ఉన్న వస్తువులు.",stock_tool:"అందుబాటులో ఉన్న నిల్వ, ధరను చూడండి.",bill_tool:"పెండింగ్ బిల్లు సిద్ధం చేయండి; యజమాని ఆమోదం అవసరం.",sales_tool:"అమ్మకాలు, ఖర్చు, లాభాన్ని చూడండి.",mcp_ready:"MCP సిద్ధంగా ఉంది",quick_bill:"రూ.225 బిల్లు డెమో",quick_stock:"స్టాక్ చూడండి",quick_low:"తక్కువ నిల్వ",quick_sales:"అమ్మకాల సారాంశం",quick_supplier:"సరఫరాదారు ముసాయిదా",quick_khata:"ఖాతా చూడండి",stop_voice:"మాట్లాడటం ఆపు",photo_button:"ఉత్పత్తి ఫోటోను అప్‌లోడ్ చేయండి",voice_button:"వాయిస్ ఇన్‌పుట్ ప్రారంభించండి",send:"పంపండి",photo_unavailable:"విజన్ అందుబాటులో లేదు. ఉత్పత్తిని గుర్తించలేదు; బిల్లు సృష్టించలేదు.",photo_invalid:"అప్‌లోడ్ చేసిన చిత్రం చెల్లదు."},
 hi:{title:"स्मार्ट दुकान सहायक",chat_title:"किराना सहायक",reset_button:"डेमो रीसेट",today_sales:"आज की बिक्री",low_stock_label:"कम स्टॉक",expiring:"जल्द समाप्त",khata_outstanding:"कुल खाता बकाया",stock_overview:"स्टॉक विवरण",refresh:"रिफ्रेश",confirm_reset:"डेमो डेटा रीसेट करें?",reset_details:"20 उत्पाद वापस आएंगे; बिक्री और खाता साफ होंगे।",cancel:"रद्द करें",receipt:"लंबित रसीद",grand_total:"कुल राशि",approve:"स्वीकृत करें",reject:"अस्वीकार करें",approved:"स्वीकृत",rejected:"अस्वीकृत",processing:"प्रक्रिया जारी है...",greeting:"नमस्ते! मैं स्टॉक, बिल, बिक्री, आपूर्तिकर्ता मसौदे, खाता और एक्सपायरी में मदद कर सकता हूँ।",reset_done:"डेमो रीसेट पूरा। 20 उत्पादों का शुरुआती डेटा वापस आ गया।",voice_unsupported:"इस ब्राउज़र में वॉइस इनपुट उपलब्ध नहीं है।",listening:"सुन रहा हूँ...",voice_error:"वॉइस त्रुटि",dashboard_error:"डैशबोर्ड अपडेट नहीं हुआ।",language_set:"भाषा हिन्दी में बदली गई।",input:"स्टॉक, बिल या खाते के बारे में पूछें...",provider_gemini:"Gemini तैयार है",provider_groq:"Groq तैयार है",provider_deterministic:"नियतात्मक विकल्प",provider_pending:"AI कॉन्फ़िगर है; कनेक्शन सत्यापित नहीं",low_tool:"रीऑर्डर स्तर से नीचे के उत्पाद।",stock_tool:"उपलब्ध मात्रा और कीमत देखें।",bill_tool:"लंबित बिल तैयार करें; मालिक की स्वीकृति आवश्यक है।",sales_tool:"बिक्री, लागत और लाभ का सारांश।",mcp_ready:"MCP तैयार है",quick_bill:"₹225 बिल डेमो",quick_stock:"स्टॉक देखें",quick_low:"कम स्टॉक",quick_sales:"बिक्री सारांश",quick_supplier:"आपूर्तिकर्ता मसौदा",quick_khata:"खाता देखें",stop_voice:"बोलना बंद करें",photo_button:"उत्पाद की फोटो अपलोड करें",voice_button:"वॉइस इनपुट शुरू करें",send:"भेजें",photo_unavailable:"विज़न उपलब्ध नहीं है। उत्पाद पहचाना नहीं गया और बिल नहीं बना।",photo_invalid:"अपलोड की गई तस्वीर मान्य नहीं है।"},
 ta:{title:"ஸ்மார்ட் கடை உதவியாளர்",chat_title:"கிரானா உதவியாளர்",reset_button:"டெமோ மீட்டமை",today_sales:"இன்றைய விற்பனை",low_stock_label:"குறைந்த இருப்பு",expiring:"விரைவில் காலாவதி",khata_outstanding:"கணக்கு நிலுவை",stock_overview:"இருப்பு விவரம்",refresh:"புதுப்பி",confirm_reset:"டெமோ தரவை மீட்டமைக்கவா?",reset_details:"20 பொருட்கள் மீளமைக்கப்படும்; விற்பனையும் கணக்கும் அழிக்கப்படும்.",cancel:"ரத்து",receipt:"நிலுவை ரசீது",grand_total:"மொத்தம்",approve:"ஒப்புதல்",reject:"நிராகரி",approved:"ஒப்புதல் அளிக்கப்பட்டது",rejected:"நிராகரிக்கப்பட்டது",processing:"செயலாக்கப்படுகிறது...",greeting:"வணக்கம்! இருப்பு, பில், விற்பனை, விநியோகஸ்தர் வரைவு, கணக்கு மற்றும் காலாவதியில் உதவுகிறேன்.",reset_done:"டெமோ மீட்டமைப்பு முடிந்தது. 20 பொருட்களின் தொடக்கத் தரவு மீட்டெடுக்கப்பட்டது.",voice_unsupported:"இந்த உலாவியில் குரல் உள்ளீடு ஆதரிக்கப்படவில்லை.",listening:"கேட்கிறேன்...",voice_error:"குரல் பிழை",dashboard_error:"டாஷ்போர்டு புதுப்பிக்க முடியவில்லை.",language_set:"மொழி தமிழாக மாற்றப்பட்டது.",input:"இருப்பு, பில் அல்லது கணக்கு பற்றி கேளுங்கள்...",provider_gemini:"Gemini தயாராக உள்ளது",provider_groq:"Groq தயாராக உள்ளது",provider_deterministic:"தானியங்கி மாற்று பதில்",provider_pending:"AI அமைக்கப்பட்டது; இணைப்பு சரிபார்க்கப்படவில்லை",low_tool:"மறுஆர்டர் அளவுக்குக் கீழே உள்ள பொருட்கள்.",stock_tool:"இருப்பு அளவு மற்றும் விலையைப் பார்க்கவும்.",bill_tool:"நிலுவை பில்லைத் தயார் செய்யவும்; உரிமையாளர் ஒப்புதல் தேவை.",sales_tool:"விற்பனை, செலவு, லாப சுருக்கம்.",mcp_ready:"MCP தயார்",quick_bill:"₹225 பில் டெமோ",quick_stock:"இருப்பைப் பார்க்க",quick_low:"குறைந்த இருப்பு",quick_sales:"விற்பனை சுருக்கம்",quick_supplier:"விநியோகஸ்தர் வரைவு",quick_khata:"கணக்கைப் பார்க்க",stop_voice:"பேச்சை நிறுத்து",photo_button:"பொருள் புகைப்படத்தை பதிவேற்றவும்",voice_button:"குரல் உள்ளீட்டை தொடங்கு",send:"அனுப்பு",photo_unavailable:"காட்சி அடையாளம் கிடைக்கவில்லை. பொருள் கண்டறியப்படவில்லை; பில் உருவாக்கப்படவில்லை.",photo_invalid:"பதிவேற்றிய படம் செல்லாது."}
};
const PRODUCT_NAMES={
 te:{Rice:"బియ్యం",Soap:"సబ్బు",Milk:"పాలు",Curd:"పెరుగు",Bread:"బ్రెడ్",Sugar:"చక్కెర"},
 hi:{Rice:"चावल",Soap:"साबुन",Milk:"दूध",Curd:"दही",Bread:"ब्रेड",Sugar:"चीनी"},
 ta:{Rice:"அரிசி",Soap:"சோப்பு",Milk:"பால்",Curd:"தயிர்",Bread:"ரொட்டி",Sugar:"சர்க்கரை"}
};
const UNIT_NAMES={
 te:{kg:"కిలో",piece:"ముక్క",litre:"లీటర్",packet:"ప్యాకెట్"},
 hi:{kg:"किलो",piece:"नग",litre:"लीटर",packet:"पैकेट"},
 ta:{kg:"கிலோ",piece:"துண்டு",litre:"லிட்டர்",packet:"பொதி"}
};
const API_ERRORS={
 en:{duplicate_approval:"This bill was already approved.",bill_not_found:"Pending bill was not found.",bill_expired:"This bill expired. Please create it again.",insufficient_stock:"Stock changed before approval; this bill cannot be completed.",invalid_image:"The uploaded image is invalid.",image_too_large:"Image must be 5MB or smaller.",vision_not_configured:"Vision is unavailable. No product was identified and no bill was created."},
 te:{duplicate_approval:"ఈ బిల్లు ఇప్పటికే ఆమోదించబడింది.",bill_not_found:"పెండింగ్ బిల్లు కనబడలేదు.",bill_expired:"ఈ బిల్లు గడువు ముగిసింది. మళ్లీ బిల్లు సృష్టించండి.",insufficient_stock:"స్టాక్ మారింది; ఈ బిల్లును పూర్తి చేయలేము.",invalid_image:"అప్‌లోడ్ చేసిన చిత్రం చెల్లదు.",image_too_large:"చిత్రం 5MB లేదా అంతకంటే చిన్నదిగా ఉండాలి.",vision_not_configured:"విజన్ అందుబాటులో లేదు. ఉత్పత్తిని గుర్తించలేదు; బిల్లు సృష్టించలేదు."},
 hi:{duplicate_approval:"यह बिल पहले ही स्वीकृत हो चुका है।",bill_not_found:"लंबित बिल नहीं मिला।",bill_expired:"यह बिल समाप्त हो गया। कृपया फिर से बनाएं।",insufficient_stock:"स्टॉक बदल गया; यह बिल पूरा नहीं किया जा सकता।",invalid_image:"अपलोड की गई तस्वीर मान्य नहीं है।",image_too_large:"तस्वीर 5MB या उससे छोटी होनी चाहिए।",vision_not_configured:"विज़न उपलब्ध नहीं है। उत्पाद पहचाना नहीं गया और बिल नहीं बना।"},
 ta:{duplicate_approval:"இந்த பில் ஏற்கனவே ஒப்புதல் பெற்றது.",bill_not_found:"நிலுவை பில் கிடைக்கவில்லை.",bill_expired:"இந்த பில்லின் காலம் முடிந்தது. மீண்டும் உருவாக்கவும்.",insufficient_stock:"இருப்பு மாறிவிட்டது; இந்த பில்லை முடிக்க முடியாது.",invalid_image:"பதிவேற்றிய படம் செல்லாது.",image_too_large:"படம் 5MB அல்லது அதற்கு குறைவாக இருக்க வேண்டும்.",vision_not_configured:"காட்சி அடையாளம் கிடைக்கவில்லை. பொருள் கண்டறியப்படவில்லை; பில் உருவாக்கப்படவில்லை."}
};
function ui(key){return (UI[state.language]||UI.en)[key]||UI.en[key]||key}
function productName(name){return (PRODUCT_NAMES[state.language]||{})[name]||name}
function unitName(unit){return (UNIT_NAMES[state.language]||{})[unit]||unit}
function applyLanguage(){
 document.documentElement.lang={en:"en",te:"te",hi:"hi",ta:"ta"}[state.language];
 document.querySelectorAll("[data-i18n]").forEach(el=>{const key=el.dataset.i18n;el.textContent=ui(key)});
 document.querySelectorAll("[data-i18n-title]").forEach(el=>{el.title=ui(el.dataset.i18nTitle)});
 document.querySelectorAll("[data-i18n-aria]").forEach(el=>{el.setAttribute("aria-label",ui(el.dataset.i18nAria))});
 $("messageInput").placeholder=ui("input");
 $("modelStatus").textContent=ui("provider_deterministic");
}
function toast(value){const el=$("toast");el.textContent=value;el.classList.add("show");setTimeout(()=>el.classList.remove("show"),2400)}
function addMessage(role,value,meta={}){
 const el=document.createElement("div");el.className=`message ${role}`;el.append(document.createTextNode(value));
 if(meta.toolUsed||meta.modelUsed){const details=document.createElement("div");details.className="message-meta";
  (meta.toolUsed||[]).forEach(name=>{const badge=document.createElement("span");badge.className="tool-badge";badge.textContent=`MCP ${name}`;details.append(badge)});
  if(meta.modelUsed)details.append(document.createTextNode(` • ${meta.modelUsed}`));el.append(details)}
 $("chatMessages").append(el);$("chatMessages").scrollTop=$("chatMessages").scrollHeight;return el;
}
function localizedError(data){
 const error=data?.detail?.error||data?.error;
 return (API_ERRORS[state.language]||API_ERRORS.en)[error]||ui("dashboard_error");
}
function receiptCard(card){
 const el=document.createElement("div");el.className="bill-card";
 const heading=document.createElement("h3");heading.textContent=`${ui("receipt")} • ${card.bill_id}`;el.append(heading);
 card.items.forEach(item=>{const line=document.createElement("div");line.className="bill-line";
  const label=document.createElement("span");label.textContent=`${item.quantity} ${unitName(item.unit)} ${productName(item.name)}`;
  const total=document.createElement("span");total.textContent=`₹${item.subtotal}`;line.append(label,total);el.append(line)});
 const totalLine=document.createElement("div");totalLine.className="bill-line bill-total";
 totalLine.innerHTML=`<span>${ui("grand_total")}</span><span>₹${card.total}</span>`;el.append(totalLine);
 const actions=document.createElement("div");actions.className="bill-actions";
 const approve=document.createElement("button");approve.className="approve";approve.type="button";approve.textContent=ui("approve");
 const reject=document.createElement("button");reject.className="reject";reject.type="button";reject.textContent=ui("reject");
 approve.onclick=()=>approveBill(card.bill_id,"yes",el);reject.onclick=()=>approveBill(card.bill_id,"no",el);
 actions.append(approve,reject);el.append(actions);$("chatMessages").append(el);$("chatMessages").scrollTop=$("chatMessages").scrollHeight;
}
function speakReply(value){
 if(!state.voiceReplyPending||!window.speechSynthesis)return;
 state.voiceReplyPending=false;
 const utterance=new SpeechSynthesisUtterance(value);
 utterance.lang={te:"te-IN",hi:"hi-IN",ta:"ta-IN",en:"en-IN"}[state.language];
 const voices=speechSynthesis.getVoices();const voice=voices.find(item=>item.lang.toLowerCase().startsWith(state.language));
 if(voice)utterance.voice=voice;speechSynthesis.speak(utterance);
}
async function sendMessage(value){
 if(!value.trim())return;
 addMessage("user",value.trim());$("messageInput").value="";
 const waiting=addMessage("assistant",ui("processing"));
 try{
  const response=await fetch("/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({message:value,language:state.language,session_id:state.sessionId})});
  const data=await response.json();waiting.remove();
  if(!response.ok)throw new Error(localizedError(data)||ui("dashboard_error"));
  addMessage("assistant",data.reply,{toolUsed:data.tool_used,modelUsed:data.model_used});
  speakReply(data.reply);
  if(data.bill_card){state.pendingBill=data.bill_card.bill_id;receiptCard(data.bill_card)}
  refreshDashboard();
 }catch(error){waiting.textContent=error.message}
}
async function approveBill(billId,decision,card){
 const buttons=card.querySelectorAll("button");buttons.forEach(button=>button.disabled=true);
 try{
  const response=await fetch("/approve",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({bill_id:billId,decision})});
  const data=await response.json();
  if(!response.ok)throw new Error(localizedError(data)||ui("dashboard_error"));
  card.querySelector(".bill-actions").textContent=data.status==="completed"?ui("approved"):ui("rejected");
  addMessage("assistant",data.status==="completed"?localizedBillDone(billId):localizedBillRejected());
  state.pendingBill=null;refreshDashboard();
 }catch(error){buttons.forEach(button=>button.disabled=false);toast(error.message)}
}
function localizedBillDone(billId){
 return state.language==="te"?`బిల్లు ${billId} పూర్తయింది. స్టాక్ మరియు అమ్మకం నవీకరించబడ్డాయి.`:
 state.language==="hi"?`बिल ${billId} पूरा हुआ। स्टॉक और बिक्री अपडेट हो गए।`:
 state.language==="ta"?`பில் ${billId} முடிந்தது. இருப்பும் விற்பனையும் புதுப்பிக்கப்பட்டன.`:
 `Bill ${billId} completed. Stock and sale have been updated.`;
}
function localizedBillRejected(){return state.language==="te"?"బిల్లు తిరస్కరించబడింది. స్టాక్ లేదా అమ్మకంలో మార్పు లేదు.":state.language==="hi"?"बिल अस्वीकार हुआ। स्टॉक या बिक्री में कोई बदलाव नहीं हुआ।":state.language==="ta"?"பில் நிராகரிக்கப்பட்டது. இருப்பு அல்லது விற்பனையில் மாற்றமில்லை.":"Bill rejected. No stock or sale changed."}
function providerLabel(ai){
 if(ai.gemini_ready)return ui("provider_gemini");
 if(ai.groq_ready)return ui("provider_groq");
 if(ai.gemini||ai.groq)return ui("provider_pending");
 return ui("provider_deterministic");
}
function translatedToolDescription(name,english){return ui({check_stock:"stock_tool",create_bill:"bill_tool",low_stock:"low_tool",sales_summary:"sales_tool"}[name])||english}
async function refreshDashboard(){
 try{
  const today=new Date().toLocaleDateString("en-CA").slice(0,10);
  const [summary,low,expiry,khata,stock,tools,health]=await Promise.all([
   fetch(`/sales-summary?date=${today}`).then(r=>r.json()),fetch("/low-stock").then(r=>r.json()),
   fetch("/expiry-alerts").then(r=>r.json()),fetch("/khata").then(r=>r.json()),
   fetch("/stock").then(r=>r.json()),fetch("/tools").then(r=>r.json()),fetch("/health").then(r=>r.json())
  ]);
  $("todaySales").textContent=`₹${summary.total_sales||0}`;$("lowStockCount").textContent=low.count||0;
  $("expiryCount").textContent=(expiry.expiring_soon||[]).length;$("khataOutstanding").textContent=`₹${khata.total_outstanding||0}`;
  $("modelStatus").textContent=providerLabel(health.ai||{});
  $("toolStrip").replaceChildren(...tools.tools.map(tool=>{
   const article=document.createElement("article");article.className="tool-chip";
   const name=document.createElement("strong");name.textContent=tool.name;
   const desc=document.createElement("small");desc.textContent=translatedToolDescription(tool.name,tool.description);
   article.append(name,desc);return article;
  }));
  const nameKey={te:"name_te",hi:"name_hi",ta:"name_ta"}[state.language]||"name_en";
  $("stockList").replaceChildren(...(stock.products||[]).map(product=>{
   const row=document.createElement("div");row.className=`stock-row ${product.quantity<product.reorder_level?"low":""}`;
   const description=document.createElement("div");const name=document.createElement("strong");name.textContent=product[nameKey]||product.name_en;
   const unit=document.createElement("small");unit.textContent=unitName(product.unit);description.append(name,unit);
   const quantity=document.createElement("strong");quantity.textContent=product.quantity;row.append(description,quantity);return row;
  }));
 }catch(error){toast(ui("dashboard_error"))}
}
applyLanguage();$("languageSelect").value=state.language;
$("sendBtn").onclick=()=>sendMessage($("messageInput").value);
$("messageInput").addEventListener("keydown",event=>{if(event.key==="Enter")sendMessage(event.currentTarget.value)});
document.querySelectorAll("[data-message]").forEach(button=>button.onclick=()=>sendMessage(button.dataset.message));
$("languageSelect").onchange=event=>{
 state.language=event.target.value;localStorage.setItem("kirana-language",state.language);applyLanguage();toast(ui("language_set"));refreshDashboard();
};
$("resetBtn").onclick=()=>$("resetDialog").showModal();$("cancelReset").onclick=()=>$("resetDialog").close();
$("confirmReset").onclick=async()=>{
 try{const response=await fetch("/demo-reset",{method:"POST"});if(!response.ok)throw new Error();
  $("resetDialog").close();addMessage("assistant",ui("reset_done"));refreshDashboard();
 }catch(error){toast(ui("dashboard_error"))}
};
$("refreshBtn").onclick=refreshDashboard;$("stopSpeech").onclick=()=>speechSynthesis.cancel();
const SpeechRecognition=window.SpeechRecognition||window.webkitSpeechRecognition;
$("micBtn").onclick=()=>{
 if(!SpeechRecognition){toast(ui("voice_unsupported"));return}
 const recognition=new SpeechRecognition();recognition.lang={en:"en-IN",te:"te-IN",hi:"hi-IN",ta:"ta-IN"}[state.language];recognition.interimResults=false;
 recognition.onstart=()=>toast(ui("listening"));
 recognition.onresult=event=>{state.voiceReplyPending=true;sendMessage(event.results[0][0].transcript)};
 recognition.onerror=event=>toast(`${ui("voice_error")}: ${event.error}`);
 recognition.start();
};
$("photoBtn").onclick=()=>$("photoInput").click();
$("photoInput").onchange=async event=>{
 const file=event.target.files[0];if(!file)return;
 const form=new FormData();form.append("file",file);
 try{const response=await fetch("/photo",{method:"POST",body:form});const data=await response.json();addMessage("assistant",localizedError(data))}
 catch(error){toast(ui("dashboard_error"))}
 event.target.value="";
};
addMessage("assistant",ui("greeting"));refreshDashboard();
