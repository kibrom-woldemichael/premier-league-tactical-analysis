// Replace the path. Power Query Advanced Editor: name this query Events.
let
    Source = Csv.Document(File.Contents("C:\portfolio\data\processed\tactical_events.csv"),[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"event_id", type text}, {"event_index", Int64.Type}, {"match_id", Int64.Type}, {"team", type text}, {"player", type text}, {"type", type text}, {"period", Int64.Type}, {"minute", Int64.Type}, {"second", Int64.Type}, {"elapsed_minute", type number}, {"x", type number}, {"y", type number}, {"end_x", type number}, {"end_y", type number}, {"xg", type number}, {"pass_complete", Int64.Type}})
in
    Typed
