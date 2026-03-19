function showSuggestions(url, transcript) {
  fetch("/suggest", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({ video: url, transcript: transcript, method: "both" }) 
  })
  .then(res => res.json())
  .then(data => {
    const list = document.getElementById("video-list");
    list.innerHTML = "";

    // Related videos section
    if (data.related && data.related.length > 0) {
      const header = document.createElement("h3");
      header.textContent = "🔗 Related Videos";
      list.appendChild(header);

      data.related.forEach(v => {
        const li = document.createElement("li");
        li.innerHTML = `<a href="${v.url}" target="_blank">${v.title}</a> <small>(${v.channelTitle})</small>`;
        list.appendChild(li);
      });
    }

    // Content-based section
    if (data.content && data.content.length > 0) {
      const header = document.createElement("h3");
      header.textContent = "📖 Content-based Suggestions (topic/keywords)";
      list.appendChild(header);

      data.content.forEach(v => {
        const li = document.createElement("li");
        li.innerHTML = `<a href="${v.url}" target="_blank">${v.title}</a> <small>(${v.channelTitle})</small>`;
        list.appendChild(li);
      });
    }

    if ((!data.related || data.related.length === 0) && 
        (!data.content || data.content.length === 0)) {
      const msg = document.createElement("p");
      msg.textContent = "❌ No suggestions found.";
      list.appendChild(msg);
    }
  })
  .catch(err => {
    console.error("Error fetching suggestions:", err);
    const list = document.getElementById("video-list");
    list.innerHTML = "<p style='color:red'>⚠️ Failed to fetch suggestions.</p>";
  });
}
