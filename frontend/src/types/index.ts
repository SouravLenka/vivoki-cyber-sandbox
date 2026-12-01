export type Evidence = {id:string;filename:string;type:string;size:string;modified:string;content:any};
export type Finding = {id:string;title:string;description:string;evidence_refs:string[]};
export type Scenario = {company:string;incident_id:string;title:string;briefing:string;evidence:Evidence[];findings:Finding[];controls:string[];actions:string[]};
export type Decision = {classification:string;severity:string;evidence_refs:string[];controls:string[];actions:string[];notes:string};
export type InboxMessage = {key:string;from:string;role:string;subject:string;body:string;unlocked:boolean;read:boolean;reply?:{subject:string;body:string;status:string;edit_count:number}|null};
export type AttemptState = {id:number;status:string;decisions:Record<string,Decision>;unlocked_messages:string[];unread_count:number;opened_evidence:string[];priority:string[];time_spent_seconds?:number;activity?:{event_type:string;payload:any;created_at:string}[]};
