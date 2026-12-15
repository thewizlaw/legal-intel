// export default function SearchResult({
//   result,
//   rank,
// }) {
//   return (
//     <article className="result-card">
//       <div className="result-header">
//         <div className="result-rank">
//           #{rank}
//         </div>

//         <div>
//           <div className="section-number">
//             Section {result.section}
//           </div>

//           <h3>{result.heading}</h3>
//         </div>
//       </div>

//       <p className="result-text">
//         {result.text}
//       </p>

//       <div className="result-meta">
//         <div>
//           <span>BGE-M3</span>
//           <strong>
//             {result.vector_similarity?.toFixed(4)}
//           </strong>
//         </div>

//         <div>
//           <span>Reranker</span>
//           <strong>
//             {result.rerank_score?.toFixed(4)}
//           </strong>
//         </div>

//         {result.page && (
//           <div>
//             <span>Page</span>
//             <strong>{result.page}</strong>
//           </div>
//         )}
//       </div>
//     </article>
//   );
// }