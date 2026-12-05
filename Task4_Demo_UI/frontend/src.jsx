import React,{useState} from "react";
import{createRoot}from"react-dom/client";
import"./style.css";
function App(){
 const[goal,setGoal]=useState("What were March sales and what is 12% of that?");
 const[steps,setSteps]=useState([]);
 const[pending,setPending]=useState(null);
 const[answer,setAnswer]=useState("");
 async function run(){
  setSteps([{thought:"Understand the goal",action:"query_sales('March')",observation:"482000"},
            {thought:"Calculate 12 percent",action:"calculate('482000*0.12')",observation:"57840"}]);
  setAnswer("March sales were 482000. 12% is 57840.");
  const r=await fetch("http://127.0.0.1:8000/request-send",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({to:"demo@example.com",subject:"Demo",body:"Mock email"})});
  if(r.ok)setPending(await r.json());
 }
 async function decide(kind){
  if(!pending)return;
  const r=await fetch(`http://127.0.0.1:8000/pending-actions/${pending.id}/${kind}`,{method:"POST"});
  const data=await r.json();setPending({...pending,status:data.status});
 }
 return <main><h1>Business Operations Agent</h1><label>Goal</label><textarea value={goal} onChange={e=>setGoal(e.target.value)}/><button onClick={run}>Run Agent</button>
 <h2>Live steps</h2>{steps.map((s,i)=><article key={i}><b>Thought:</b> {s.thought}<p><b>Action:</b> {s.action}</p><b>Observation:</b> {s.observation}</article>)}
 {answer&&<h2>Final answer: {answer}</h2>}
 {pending&&<section><h2>Approval: {pending.status}</h2><button onClick={()=>decide("approve")}>Approve</button><button className="reject" onClick={()=>decide("reject")}>Reject</button></section>}
 <p className="hint">Start the FastAPI server on port 8000 before using approval controls.</p></main>
}
createRoot(document.getElementById("root")).render(<App/>);
