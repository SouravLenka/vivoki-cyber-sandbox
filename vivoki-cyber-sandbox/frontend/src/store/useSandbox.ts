import {create} from 'zustand';
import type {Scenario,AttemptState,InboxMessage} from '@/types';
type Store={scenario:Scenario|null;state:AttemptState|null;inbox:InboxMessage[];activeTab:string;setScenario:(s:Scenario)=>void;setState:(s:AttemptState)=>void;setInbox:(m:InboxMessage[])=>void;setTab:(t:string)=>void;};
export const useSandbox=create<Store>((set)=>({scenario:null,state:null,inbox:[],activeTab:'evidence',setScenario:(scenario)=>set({scenario}),setState:(state)=>set({state}),setInbox:(inbox)=>set({inbox}),setTab:(activeTab)=>set({activeTab})}));
