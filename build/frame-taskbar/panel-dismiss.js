export function containsActor(root,target){if(!root||!target)return false;for(let a=target;a;a=a.get_parent?.())if(a===root)return true;return false;}
