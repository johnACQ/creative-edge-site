"""Google reviews shown on the site, word for word from the business's Google profile.

Read from the owner API 2026-12-21: average 5, total 5. Newest first, as Google shows them.
Never edit a review's words. To shorten one, cut whole sentences only.
A new review on Google means updating COUNT, RATING and REVIEWS here, then rebuilding.
No aggregateRating or Review schema for these: Google does not allow a business to
mark up reviews of itself on its own site.
"""
RATING = "5.0"
COUNT = 5
REVIEWS = [
    dict(key='pam', name='Pam B.', when='November 2026', stars=5,
         text="We absolutely love how our landscaping turned out! The entire experience was great, and the team did such a beautiful job. They took pride in their work, paid attention to all the little details and really brought our vision to life. We are thrilled with the results and would recommend them without hesitation!\nPam & Dane"),
    dict(key='nola', name='Nola M.', when='November 2026', stars=5,
         text="Brad and his team were exceptional in bringing our vision to life for our yard.  He was really patient as we explained our goals for our space and was really flexible in costing out options for us.  His team worked hard to make sure we were delighted with the end result.  Brad was very responsive and I would not hesitate to recommend him to complete your landscaping our outdoor project."),
    dict(key='rosmarie', name='Rosmarie R.', when='October 2026', stars=5,
         text="Excellent service, very professional prompt and courteous. Wonderful to deal with."),
    dict(key='lori', name='Lori H.', when='October 2026', stars=5,
         text="Working with the Creative Edge Outdoor Living team this past late summer and early fall was a wonderful experience! Their professionalism, creative ideas, and attention to detail made the process a pleasure. The team was knowledgeable, hardworking, and fun to work with. We especially appreciated the weekly updates and outstanding communication throughout the project. We look forward to welcoming them back in the spring to finish everything up! THANK YOU! Would definitely highly recommend them!"),
    dict(key='deanna', name='Deanna B.', when='October 2026', stars=5,
         text="I was very pleased with the service I received from Creative Edge.  They were very prompt, kind and patient with my ideas on the landscaping. They also provided great suggestions and knowledge of the plants. The crew were very curious and enjoyed their job. They all worked quick and efficient to get the job done. I totally recommend Creative Edge Landscaping.\n\nDeanna"),
]
