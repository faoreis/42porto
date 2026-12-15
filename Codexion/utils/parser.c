int ft_validate_args(char **argv)
{
    int i;
    bool is_valid;

    i = 1;
    is_valid = true;
    while (argv[i] != NULL)
    {
        if (is_valid == false)
            return (1);
        
        if (argv[i + 1] == NULL)
            return (1);
        else
            is_valid = ft_is_valid_number(argv[i]);
    }
}

