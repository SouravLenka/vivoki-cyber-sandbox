import type {Scenario,AttemptState,InboxMessage} from '@/types';
const BASE=process.env.NEXT_PUBLIC_API_URL || '/api/v1';
let token='';
export function setToken(value:string){token=value;if(typeof window!=='undefined')localStorage.setItem('vivoki-token',value)}
export function getToken(){if(typeof window!=='undefined'&&!token)token=localStorage.getItem('vivoki-token')||'';return token}
async function request<T>(path:string,init:RequestInit={}):Promise<T>{
 const headers=new Headers(init.headers);headers.set('Content-Type','application/json');if(getToken())headers.set('X-Attempt-Token',getToken());
 const response=await fetch(`${BASE}${path}`,{...init,headers});const data=await response.json().catch(()=>({}));if(!response.ok)throw new Error(data?.detail||data?.error?.message||`Request failed (${response.status})`);return data as T;
}
export const api={
 create:(name:string,email:string)=>request<{attempt_id:number;attempt_token:string}>('/attempts',{method:'POST',body:JSON.stringify({name,email})}),
 scenario:()=>request<Scenario>('/scenario'),
 state:(id:string)=>request<AttemptState>(`/attempts/${id}`),
 evidence:(id:string)=>request<any>(`/evidence/${id}`),
 view:(attempt:string,file:string,duration:number)=>request<any>(`/attempts/${attempt}/evidence/${file}/view`,{method:'POST',body:JSON.stringify({duration_seconds:duration})}),
 triage:(attempt:string,finding:string,data:any)=>request<any>(`/attempts/${attempt}/triage/${finding}`,{method:'PUT',body:JSON.stringify(data)}),
 priority:(attempt:string,ranking:string[])=>request<any>(`/attempts/${attempt}/priority`,{method:'PUT',body:JSON.stringify({ranking})}),
 inbox:(attempt:string)=>request<InboxMessage[]>(`/attempts/${attempt}/inbox`),
 read:(attempt:string,key:string)=>request<any>(`/attempts/${attempt}/inbox/${key}/read`,{method:'POST'}),
 reply:(attempt:string,key:string,subject:string,body:string)=>request<any>(`/attempts/${attempt}/inbox/${key}/reply`,{method:'PUT',body:JSON.stringify({subject,body})}),
 send:(attempt:string,key:string)=>request<any>(`/attempts/${attempt}/inbox/${key}/reply/send`,{method:'POST'}),
 submit:(attempt:string)=>request<any>(`/attempts/${attempt}/submit`,{method:'POST'}),
 results:(attempt:string)=>request<any>(`/attempts/${attempt}/results`),
 event:(attempt:string,event_type:string,payload:any={})=>request<any>(`/attempts/${attempt}/events`,{method:'POST',body:JSON.stringify({event_type,payload})})
};
