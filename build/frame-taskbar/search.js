export function searchRank(name,id,query){
 const n=name.toLocaleLowerCase(),i=id.toLocaleLowerCase(),q=query.toLocaleLowerCase();
 if(n===q)return 0;
 if(n.startsWith(q))return 1;
 if(n.split(/\s+/).some(word=>word.startsWith(q)))return 2;
 if(n.includes(q))return 3;
 return i.includes(q)?4:5;
}
