/* Tom Select owns the dropdown, keyboard navigation and accessible option state. */
function createJournalFilters(date,onChange){
  const day=document.getElementById('day');
  const status=document.getElementById('filter');
  // A public-data refresh mounts the same form again: dispose old component instances.
  for(const select of [day,status]){select.tomselect?.destroy();select.removeAttribute('aria-hidden')}
  const weekdays=['周日','周一','周二','周三','周四','周五','周六'];
  day.replaceChildren(new Option('全部日期',''));
  for(let i=0;i<7;i++){
    const value=date(i);
    const weekday=weekdays[new Date(value+'T00:00:00Z').getUTCDay()];
    day.add(new Option(value.slice(5).replace('-','/')+' · '+(i===0?'今天':i===1?'昨天':weekday),value));
  }
  const selects=[day,status].map(select=>typeof TomSelect==='function'?new TomSelect(select,{
    create:false,controlInput:'<input type="text" readonly inputmode="none">',allowEmptyOption:true,searchField:[],
    maxItems:1,closeAfterSelect:true,onDelete:()=>false,sortField:[{field:'$order'}],dropdownParent:'body',onChange,
    onInitialize(){
      this.input.setAttribute('aria-hidden','true');
      if(typeof FloatingUIDOM==='undefined')return;
      const instance=this;
      const {autoUpdate,computePosition,offset,flip,shift,size}=FloatingUIDOM;
      let cleanup,maximumHeight=352;
      const stop=()=>{cleanup?.();cleanup=null};
      const update=()=>{
        if(!instance.isOpen)return;
        Object.assign(instance.dropdown.style,{position:'fixed',margin:'0'});
        computePosition(instance.control,instance.dropdown,{
          strategy:'fixed',placement:'bottom-start',
          middleware:[offset(6),flip({padding:8}),shift({padding:8}),size({padding:8,
            apply({availableHeight,rects}){
              instance.dropdown.style.width=rects.reference.width+'px';
              instance.dropdown_content.style.maxHeight=Math.max(0,Math.min(maximumHeight,availableHeight-12))+'px';
            }
          })]
        }).then(({x,y})=>{
          if(instance.isOpen)Object.assign(instance.dropdown.style,{left:x+'px',top:y+'px'});
        });
      };
      instance.hook('instead','positionDropdown',update);
      instance.on('dropdown_open',()=>{
        stop();
        instance.dropdown_content.style.maxHeight='';
        maximumHeight=parseFloat(getComputedStyle(instance.dropdown_content).maxHeight);
        cleanup=autoUpdate(instance.control,instance.dropdown,update);
      });
      instance.on('dropdown_close',stop);
      instance.on('destroy',stop);
    }
  }):null);
  // Keep the form usable if the local component asset cannot load.
  for(let i=0;i<selects.length;i++)if(!selects[i])[day,status][i].onchange=onChange;
  return {
    reset(view,value=''){
      const values=[value,view==='review'?'待纠错':'全部状态'];
      [day,status].forEach((select,i)=>{
        if(selects[i]){selects[i].close();selects[i].setValue(values[i],true)}
        else select.value=values[i];
      });
      document.getElementById('status-field').hidden=view==='review';
      document.querySelector('.tools').classList.toggle('review-tools',view==='review');
      document.getElementById('query').value='';
    }
  };
}
