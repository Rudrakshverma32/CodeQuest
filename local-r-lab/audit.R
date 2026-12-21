audit <- function(batch) {
  stopifnot(is.character(batch), length(batch)==1L, !is.na(batch))
  fields <- strsplit(paste0(batch,",END"), ",", fixed=TRUE)[[1]]
  fields <- fields[-length(fields)]
  kind <- rep("invalid",length(fields))
  kind[fields=="NA"] <- "missing"
  value <- rep(NA_real_,length(fields))
  digits <- grepl("^[0-9]{1,3}$",fields)
  value[digits] <- as.numeric(fields[digits])
  value[value>100 & !is.na(value)] <- NA_real_
  kind[!is.na(value)] <- "valid"
  data.frame(field=fields, kind=kind, value=value,
             alert=!is.na(value) & value>=80,stringsAsFactors=FALSE)
}

report <- function(rows) {
  c(sum(rows$kind=="valid"), sum(rows$kind=="missing"),
    sum(rows$kind=="invalid"),sum(rows$value,na.rm=TRUE),sum(rows$alert))
}
