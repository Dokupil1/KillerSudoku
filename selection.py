"""Apply the tested web bundle delta to the pinned CageworkBeta archive."""
from pathlib import Path
import base64, hashlib, json, zlib, subprocess
root = Path("CageworkBeta")
source = root / "web-source"
patch = r"""--- a/src/components/cagework/app.tsx
+++ b/src/components/cagework/app.tsx
@@ -895,20 +895,13 @@
   const sumRef = useRef<number[]>([]);
   const [sumCells, setSumCells] = useState<number[]>([]);
   const [summing, setSumming] = useState(false);
-  useEffect(()=>{
-    if (!summing) return;
-    const stop=(e:TouchEvent)=>{if(e.cancelable && e.touches.length===1)e.preventDefault()};
-    const el=boardRef.current;
-    el?.addEventListener("touchmove",stop,{passive:false});
-    return ()=>el?.removeEventListener("touchmove",stop);
-  },[summing]);
   const gesture = useRef<{
     id: number;
     start: number;
     last: number;
     x: number;
     y: number;
-    mode: "undecided" | "scroll" | "select";
+    mode: "undecided" | "select";
     moved: boolean;
   } | null>(null);
   useEffect(() => {
@@ -918,12 +911,13 @@
     const el = boardRef.current;
     if (!el) return;
     const block = (event: TouchEvent) => {
-      if (gesture.current?.mode === "select") event.preventDefault();
+      if (gesture.current && event.cancelable) event.preventDefault();
     };
     el.addEventListener("touchmove", block, { passive: false });
     return () => el.removeEventListener("touchmove", block);
   }, []);
   useEffect(() => {
+    setSumming(false);
     sumRef.current = [];
     setSumCells([]);
   }, [play.puzzle.id]);
@@ -980,31 +974,16 @@
     if (e.pointerType === "mouse" && e.button !== 0) return;
     const cell = cellFromPoint(e.clientX, e.clientY);
     if (cell == null) return;
-    if (summing) {
-      e.preventDefault();
-      try {
-        e.currentTarget.setPointerCapture(e.pointerId);
-      } catch {
-        /* untrusted or unsupported */
-      }
-      gesture.current = {
-        id: e.pointerId,
-        start: cell,
-        last: cell,
-        x: e.clientX,
-        y: e.clientY,
-        mode: "select",
-        moved: false,
-      };
-      return;
-    }
+    if (!e.isPrimary || play.paused || play.won) return;
+    e.preventDefault();
+    try { e.currentTarget.setPointerCapture(e.pointerId); } catch {}
     gesture.current = {
       id: e.pointerId,
       start: cell,
       last: cell,
       x: e.clientX,
       y: e.clientY,
-      mode: "undecided",
+      mode: summing ? "select" : "undecided",
       moved: false,
     };
   }
@@ -1012,16 +991,13 @@
   function onBoardPointerMove(e: ReactPointerEvent<HTMLDivElement>) {
     const current = gesture.current;
     if (!current || current.id !== e.pointerId) return;
-    if (current.mode !== "select") {
-      const dx = e.clientX - current.x;
-      const dy = e.clientY - current.y;
-      if (dx * dx + dy * dy > 36) current.mode = "scroll";
-      return;
-    }
     const cell = cellFromPoint(e.clientX, e.clientY);
     if (cell == null) return;
     if (cell === current.last) return;
     if (!current.moved) {
+      if (Math.hypot(e.clientX-current.x,e.clientY-current.y)<6) return;
+      current.mode = "select";
+      setSumming(true);
       current.moved = true;
       addSumCell(current.start);
     }
@@ -1034,13 +1010,14 @@
   function onBoardPointerUp(e: ReactPointerEvent<HTMLDivElement>) {
     const current = gesture.current;
     if (!current || current.id !== e.pointerId) return;
+    onBoardPointerMove(e);
     gesture.current = null;
     if (current.mode === "select") {
       if (!current.moved) toggleSumCell(current.start);
       onSelect(current.last);
       return;
     }
-    if (current.mode === "scroll") return;
+
     clearSum();
     onSelect(current.start);
   }
@@ -1057,19 +1034,14 @@
           aria-pressed={summing}
           onClick={() => {if(summing) clearSum(); setSumming(!summing)}}
         >
-          {summing ? "Done" : "Sum"}
+          {summing ? "Done" : "Select"}
         </button>
         {summedCages.length > 0 ? (
           <>
             <h1 className="sum-live" aria-live="polite">
-              <b>Digits <em>{picked.total}</em></b><b>Cages <em>{sumTotal}</em></b>
+              {sumCells.length} selected
             </h1>
-            <button type="button" className="note-fill" disabled={!picked.empty} onClick={() => onFillNotes(sumCells)}>
-              Auto notes
-            </button>
-            <button type="button" className="clear-sum" onClick={clearSum}>
-              Clear
-            </button>
+            <button type="button" className="clear-sum" onClick={()=>{clearSum();setSumming(false)}}>Clear</button>
           </>
         ) : (
           <>
@@ -1201,7 +1173,6 @@
             cages={summedCages}
             total={sumTotal}
             summing={summing}
-            onClear={clearSum}
             onFill={picked.empty ? () => onFillNotes(sumCells) : undefined}
           />
           {!summing && <ComboReadout play={play} onToggle={onToggleStruck} />}
@@ -1251,7 +1222,7 @@
             <Eraser size={16} aria-hidden />
             Erase
           </button>
-          <button type="button" className="tool" onClick={onHint}>
+          <button type="button" className="tool" onClick={()=>{clearSum();setSumming(false);onHint()}}>
             <Lightbulb size={16} aria-hidden />
             Coach
           </button>
@@ -1297,42 +1268,31 @@
   cages,
   total,
   summing,
-  onClear,
   onFill,
 }: {
   picked: ReturnType<typeof selectionSummary>;
   cages: Cage[];
   total: number;
   summing: boolean;
-  onClear: () => void;
   onFill?: () => void;
 }) {
   if (cages.length === 0) {
     return (
       <p className="sum-hint">
         {summing
-          ? "Tap or drag to select cells. Auto notes fills the empty ones."
-          : "Tap Sum to add selected digits or fill pencil marks in a group."}
+          ? "Tap cells to add or remove them, or drag across a group."
+          : "Drag across cells or tap Select for sums and auto notes."}
       </p>
     );
   }
   return (
     <div className="sum-readout">
       <div className="selection-detail">
-        <p><span>{picked.digits.length ? picked.digits.join(" + ") + " =" : "Entered digits"}</span>
-          <strong>{picked.total}</strong></p>
-        <small>{picked.digits.length + picked.empty} selected · {picked.empty} empty</small>
-        <small>Cage clues: {cages.map(c => c.sum).join(" + ")}{cages.length > 1 ? " = " + total : ""}</small>
+        <p><span>Sum</span><strong>{picked.total}</strong></p>
+        <small>{picked.empty} empty · Cage clues {total}</small>
       </div>
       <div className="sum-actions">
-        {onFill && (
-          <button type="button" onClick={onFill}>
-            Auto notes
-          </button>
-        )}
-        <button type="button" onClick={onClear}>
-          Clear
-        </button>
+        <button type="button" disabled={!onFill} onClick={onFill}>Auto Notes</button>
       </div>
     </div>
   );
"""
css = """.board,.board *{-webkit-touch-callout:none}
.side .sum-readout{flex-wrap:nowrap;padding:6px 10px;gap:12px;min-height:56px}
.side .selection-detail{flex:1;gap:0}
.side .selection-detail p{justify-content:flex-start;align-items:center;line-height:1}
.side .selection-detail small{font-size:11px}
.side .sum-actions{display:flex}
.side .sum-actions button{height:44px;border-radius:12px;background:#fff;color:#124f9f;font-size:15px}
.side .sum-actions button:disabled{opacity:.55}
.top .sum-live{display:flex;align-items:center;font-size:15px}
@media(max-width:959px) and (orientation:portrait){
.play-grid:has(.sum-readout) .side{display:block;grid-row:4;align-self:start}
.play-grid:has(.sum-readout) .coach{display:none}
.play-grid .board-wrap{width:min(100%,max(210px,calc(100dvh - 260px - env(safe-area-inset-bottom))),36rem)}
}
"""
subprocess.run(["patch", "-p1"], input=patch, text=True, cwd=source, check=True)
with (source / "src/styles.css").open("a") as f:
    f.write(css)
# Store only changed byte ranges so the 50,000 puzzles stay in the original archive.
delta = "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"
bundle = bytearray((root / "www/game.js").read_bytes())
if hashlib.sha256(bundle).hexdigest() != "b8ed666c22ed0f8852abfe2ec22812d596e88faeb97e01014efe4f0b8e672c3b":
    raise ValueError("Unexpected source bundle")
for offset, value in json.loads(zlib.decompress(base64.b64decode(delta))):
    chunk = bytes.fromhex(value)
    bundle[offset:offset+len(chunk)] = chunk
del bundle[8520893:]
if hashlib.sha256(bundle).hexdigest() != "63820a479879aeb3781dc1ca51feff0dfd2f0413397aac98c6e394506f398722":
    raise ValueError("Unexpected updated bundle")
for folder in [root / "www", root / "ios/App/App/public"]:
    (folder / "game.js").write_bytes(bundle)
    with (folder / "game.css").open("a") as f:
        f.write(css)
