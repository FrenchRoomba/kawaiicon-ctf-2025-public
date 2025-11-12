fetch(
  `/api/survey/${new URLSearchParams(window.location.search).get("surveyId")}`
)
  .then((response) => response.json())
  .then((surveyJson) => {
    const survey = new Survey.Model(surveyJson);
    survey.onComplete.add((sender, options) => {
      // Store data in your data storage
      console.log(JSON.stringify(sender.data, null, 3));
    });
    survey.render(document.getElementById("surveyContainer"));
  });
