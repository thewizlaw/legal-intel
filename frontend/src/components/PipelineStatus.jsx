// export default function PipelineStatus({
//   loading,
//   hasResults,
// }) {
//   const steps = [
//     {
//       name: "Query",
//       description: "User's legal situation",
//       status: hasResults ? "complete" : "active",
//     },
//     {
//       name: "BGE-M3",
//       description: "Generate query embedding",
//       status: hasResults
//         ? "complete"
//         : loading
//         ? "active"
//         : "pending",
//     },
//     {
//       name: "Top 50",
//       description: "Vector retrieval",
//       status: hasResults
//         ? "complete"
//         : loading
//         ? "active"
//         : "pending",
//     },
//     {
//       name: "Reranker",
//       description: "Rank candidates",
//       status: hasResults
//         ? "complete"
//         : loading
//         ? "active"
//         : "pending",
//     },
//     {
//       name: "LLM",
//       description: "Coming next",
//       status: "pending",
//     },
//   ];

//   return (
//     <div className="pipeline">
//       {steps.map((step, index) => (
//         <div
//           className="pipeline-step"
//           key={step.name}
//         >
//           <div
//             className={`pipeline-icon ${step.status}`}
//           >
//             {step.status === "complete"
//               ? "✓"
//               : index + 1}
//           </div>

//           <div>
//             <strong>{step.name}</strong>
//             <span>{step.description}</span>
//           </div>

//           {index < steps.length - 1 && (
//             <div className="pipeline-arrow">
//               →
//             </div>
//           )}
//         </div>
//       ))}
//     </div>
//   );
// }