// import { useState } from "react";

// export default function SearchBar({
//   onSearch,
//   loading,
// }) {
//   const [query, setQuery] = useState("");

//   const handleSubmit = (event) => {
//     event.preventDefault();

//     const trimmedQuery = query.trim();

//     if (!trimmedQuery || loading) {
//       return;
//     }

//     onSearch(trimmedQuery);
//   };

//   return (
//     <form
//       onSubmit={handleSubmit}
//       className="search-form"
//     >
//       <input
//         type="text"
//         value={query}
//         onChange={(event) =>
//           setQuery(event.target.value)
//         }
//         placeholder="Describe your legal situation..."
//         disabled={loading}
//       />

//       <button
//         type="submit"
//         disabled={loading || !query.trim()}
//       >
//         {loading ? "Searching..." : "Search"}
//       </button>
//     </form>
//   );
// }