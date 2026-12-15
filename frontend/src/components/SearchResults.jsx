// import SearchResult from "./SearchResult";

// export default function SearchResults({
//   results,
// }) {
//   if (!results.length) {
//     return (
//       <div className="empty-state">
//         <h3>No results yet</h3>
//         <p>
//           Describe a legal situation above to
//           search the BNS.
//         </p>
//       </div>
//     );
//   }

//   return (
//     <section className="results-section">
//       <div className="results-title">
//         <div>
//           <h2>Relevant BNS Sections</h2>
//           <p>
//             Top candidates after semantic retrieval
//             and reranking.
//           </p>
//         </div>

//         <span className="result-count">
//           {results.length} sections
//         </span>
//       </div>

//       <div className="results-list">
//         {results.map((result, index) => (
//           <SearchResult
//             key={result.section}
//             result={result}
//             rank={index + 1}
//           />
//         ))}
//       </div>
//     </section>
//   );
// }